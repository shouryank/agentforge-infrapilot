import logging
from typing import Dict, Any, List
from agents.base import ADKAgent

logger = logging.getLogger(__name__)

class IncidentTimelineAgent(ADKAgent):
    """ADK 2.0 Agent responsible for constructing the chronological sequence of events."""
    
    def __init__(self):
        instruction = (
            "You are the Incident Timeline Agent. Your task is to extract timestamps and logs "
            "from all telemetry findings and reconstruct the chronological timeline of the incident."
        )
        super().__init__(name="IncidentTimelineAgent", system_instruction=instruction)

    def run_fallback(self, state: Dict[str, Any]) -> Dict[str, Any]:
        category = state.get("issue_category", "general")
        logger.info(f"Reconstructing incident timeline for category: '{category}'")
        
        timeline: List[str] = []
        
        if category == "latency":
            timeline = [
                "T-15m: GitHub release 'v1.2.0-high-cache' deployed, modifying vLLM max_model_len to 8192.",
                "T-10m: Prometheus reports first request latency metrics scaling above 1.5s.",
                "T-05m: vLLM KV Cache utilization reaches 98%; queue starts backlog build-up.",
                "T-00m: Diagnostic engine triggered due to persistent High Latency warnings."
            ]
        elif category == "crashloop":
            timeline = [
                "T-10m: GitHub release 'v1.2.1-cuda12' deployed (Upgrading base CUDA libraries to 12.4).",
                "T-08m: Kubernetes schedules new pods; container initialization starts.",
                "T-06m: Pod containers crash during launch with exit code 139 (Segmentation Fault).",
                "T-00m: Pods enter persistent CrashLoopBackOff state; diagnostic query initiated."
            ]
        elif category == "oom":
            timeline = [
                "T-20m: Prometheus registers sharp increase in query volume (spiking to 240 req/s).",
                "T-15m: vLLM KV Cache utilization hits 100%; requests swapped to host memory.",
                "T-05m: Container memory threshold breached; GKE schedules Pod OOM termination.",
                "T-00m: Kubernetes reports OOMKilled events; diagnostic engine invoked."
            ]
        elif category == "5xx_errors":
            timeline = [
                "T-15m: GitHub release 'v1.2.0-buggy-release' successfully deployed.",
                "T-10m: First batch of completions queries hit buggy path in system prompt compiler.",
                "T-08m: Prometheus error rate spikes from 0.1% to 48% (HTTP 500 completions errors).",
                "T-00m: Alerts triggered; user launches diagnostic query."
            ]
        elif category == "drift":
            timeline = [
                "T-60m: Manual scale-down executed in Cloud Console, reducing GPU pool from 4 to 2 nodes.",
                "T-45m: Kubernetes evicts pods on drained nodes; workloads compressed onto remaining nodes.",
                "T-30m: Prometheus reports CPU utilization climbing to 88% and minor latency increase.",
                "T-00m: Diagnostic query initiated; Terraform drift plan matches discrepancies."
            ]
        else:
            timeline = [
                "T-00m: Telemetry metrics retrieved; system operating normally within baseline thresholds."
            ]
            
        return {
            "incident_timeline": timeline
        }
