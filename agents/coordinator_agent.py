import logging
from typing import Dict, Any, List
from agents.base import ADKAgent
from mcp_servers.utils import resolve_scenario

logger = logging.getLogger(__name__)

class CoordinatorAgent(ADKAgent):
    """ADK 2.0 Agent responsible for classifying issues and routing to target specialists."""
    
    def __init__(self):
        instruction = (
            "You are the Coordinator Agent. Your task is to classify the user's infrastructure issue "
            "and select which agents (Kubernetes, Prometheus, vLLM, GitHub, Terraform) should "
            "perform investigation to collect telemetry evidence."
        )
        super().__init__(name="CoordinatorAgent", system_instruction=instruction)

    def run_fallback(self, state: Dict[str, Any]) -> Dict[str, Any]:
        issue = state.get("issue", "")
        scenario = resolve_scenario(issue)
        
        # Decide category and selected agents based on issue keywords
        selected_agents: List[str] = []
        category = "unknown"
        
        if scenario == "high_latency.json":
            category = "latency"
            selected_agents = ["prometheus_agent", "vllm_agent", "github_agent", "kubernetes_agent"]
        elif scenario == "pod_crashloop.json":
            category = "crashloop"
            selected_agents = ["kubernetes_agent", "github_agent", "prometheus_agent"]
        elif scenario == "gpu_memory_pressure.json":
            category = "oom"
            selected_agents = ["prometheus_agent", "vllm_agent", "kubernetes_agent"]
        elif scenario == "bad_deployment.json":
            category = "5xx_errors"
            selected_agents = ["prometheus_agent", "vllm_agent", "github_agent", "kubernetes_agent"]
        elif scenario == "terraform_resource_drift.json":
            category = "drift"
            selected_agents = ["terraform_agent", "kubernetes_agent", "github_agent", "prometheus_agent", "vllm_agent"]
        else:
            # Baseline/unrelated
            category = "general"
            selected_agents = ["kubernetes_agent", "prometheus_agent", "vllm_agent", "github_agent", "terraform_agent"]
            
        logger.info(f"Coordinator Classified Category: '{category}'. Routing to agents: {selected_agents}")
        
        return {
            "issue_category": category,
            "selected_agents": selected_agents
        }
