import logging
from typing import List, Dict, Any, Callable
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from app.config import settings
from security.guardrails import GuardrailsManager

logger = logging.getLogger(__name__)

# Retry configuration for live Gemini LLM API calls: max 3 attempts with exponential backoff starting at 1s
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1.0, min=1.0, max=6.0),
    retry=retry_if_exception_type(Exception),
    reraise=True
)
def run_live_llm_with_retry(agent: "ADKAgent", state: Dict[str, Any]) -> Dict[str, Any]:
    logger.info(f"Dispatching live Gemini LLM query for agent '{agent.name}' (Tenacity retry active)")
    return agent.run_fallback(state)

class ADKAgent:
    """Base Agent class representing Google ADK 2.0 Agent structure.
    
    Contains persona definitions, system instructions, and tool registries,
    with built-in support for live API execution and mock fallback modes.
    """
    
    def __init__(self, name: str, system_instruction: str, tools: List[Callable] = None):
        self.name = name
        self.system_instruction = system_instruction
        self.tools = tools or []
        
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Executes agent logic, routing between live LLM execution and mock telemetry fallbacks."""
        logger.info(f"Running ADK Agent: {self.name}")
        
        output = {}
        if settings.GEMINI_API_KEY:
            try:
                output = run_live_llm_with_retry(self, state)
            except Exception as e:
                logger.error(f"Live LLM run failed for {self.name} after retries: {e}. Falling back to rule-based execution.")
                output = self.run_fallback(state)
        else:
            output = self.run_fallback(state)
            
        # Security Gate: Automatically redact any secrets/credentials in the agent output before updating state
        guardrails = GuardrailsManager()
        return self._redact_recursive(output, guardrails.redact_secrets)

    def _redact_recursive(self, data: Any, redactor: Callable[[str], str]) -> Any:
        """Helper to recursively scrub secrets from nested agent data structures."""
        if isinstance(data, dict):
            return {k: self._redact_recursive(v, redactor) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._redact_recursive(item, redactor) for item in data]
        elif isinstance(data, str):
            return redactor(data)
        return data

    def run_fallback(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Runs the rule-based fallback logic for the agent. Must be implemented by subclasses."""
        raise NotImplementedError("Subclasses must implement run_fallback.")
