import logging
from typing import Dict, Any
from agents.base import ADKAgent
from mcp_servers.vllm_mcp import VllmMCPServer

logger = logging.getLogger(__name__)

class VllmAgent(ADKAgent):
    """ADK 2.0 Agent responsible for vLLM performance logs and KV cache checks."""
    
    def __init__(self):
        mcp = VllmMCPServer()
        instruction = (
            "You are the vLLM Agent. Your job is to check GPU memory and KV cache usage metrics, "
            "request waiting queue size, and prompt/generation token throughput."
        )
        super().__init__(name="VllmAgent", system_instruction=instruction, tools=[mcp.get_vllm_metrics])
        self.mcp = mcp

    def run_fallback(self, state: Dict[str, Any]) -> Dict[str, Any]:
        selected = state.get("selected_agents", [])
        if "vllm_agent" not in selected:
            logger.info("VllmAgent skipped (not selected by Coordinator)")
            return {}
            
        issue = state.get("issue", "")
        metrics = self.mcp.get_vllm_metrics(issue)
        
        gpu_cache = metrics.get("gpu_cache_usage_factor", 0.0)
        waiting = metrics.get("num_requests_waiting", 0)
        running = metrics.get("num_requests_running", 0)
        live_mode = metrics.get("live_mode", False)
        
        evidence = [
            f"vLLM Metric: GPU Cache Usage Factor = {gpu_cache*100:.2f}%",
            f"vLLM Metric: Requests Waiting in Queue = {waiting}",
            f"vLLM Metric: Requests Running = {running}",
            f"vLLM Connection Mode: {'Live Endpoint' if live_mode else 'Mock Telemetry'}"
        ]
        
        findings = {
            "vllm_findings": {
                "gpu_cache_usage_factor": gpu_cache,
                "num_requests_waiting": waiting,
                "num_requests_running": running,
                "pressure_detected": (gpu_cache > 0.90 or waiting > 10)
            },
            "evidence_vllm": evidence
        }
        return findings
