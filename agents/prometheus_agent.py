import logging
from typing import Dict, Any
from agents.base import ADKAgent
from mcp_servers.prometheus_mcp import PrometheusMCPServer

logger = logging.getLogger(__name__)

class PrometheusAgent(ADKAgent):
    """ADK 2.0 Agent responsible for metric threshold auditing."""
    
    def __init__(self):
        mcp = PrometheusMCPServer()
        instruction = (
            "You are the Prometheus Agent. Your job is to check resource utilization thresholds, "
            "P95 response latencies, and traffic failure (5xx) rates."
        )
        super().__init__(name="PrometheusAgent", system_instruction=instruction, tools=[mcp.get_prometheus_metrics])
        self.mcp = mcp

    def run_fallback(self, state: Dict[str, Any]) -> Dict[str, Any]:
        selected = state.get("selected_agents", [])
        if "prometheus_agent" not in selected:
            logger.info("PrometheusAgent skipped (not selected by Coordinator)")
            return {}
            
        issue = state.get("issue", "")
        metrics = self.mcp.get_prometheus_metrics(issue)
        
        latency = metrics.get("latency_p95", 0.0)
        error_rate = metrics.get("error_rate", 0.0)
        cpu = metrics.get("cpu_utilization", 0.0)
        gpu = metrics.get("gpu_utilization", 0.0)
        
        evidence = [
            f"Prometheus Metric: P95 Latency = {latency}s",
            f"Prometheus Metric: Error Rate = {error_rate*100:.2f}%",
            f"Prometheus Metric: CPU Utilization = {cpu*100:.2f}%",
            f"Prometheus Metric: GPU Utilization = {gpu*100:.2f}%"
        ]
        
        findings = {
            "prometheus_findings": {
                "latency_p95": latency,
                "error_rate": error_rate,
                "cpu_utilization": cpu,
                "gpu_utilization": gpu,
                "anomalous": (latency > 0.5 or error_rate > 0.02 or gpu > 0.90)
            },
            "evidence_prometheus": evidence
        }
        return findings
