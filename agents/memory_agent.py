import logging
from typing import Dict, Any
from agents.base import ADKAgent

logger = logging.getLogger(__name__)

# Mock database of resolved historical incidents
HISTORICAL_INCIDENTS = {
    "latency": (
        "Incident ID: INC-2026-088\n"
        "Summary: vLLM P95 latency spike following configuration adjustments.\n"
        "Root Cause: GPU KV Cache saturation caused by increased max_model_len.\n"
        "Resolution: Decreased model token length to 4096 and restored cache allocation limits."
    ),
    "crashloop": (
        "Incident ID: INC-2026-042\n"
        "Summary: Pods failing to launch with exit code 139.\n"
        "Root Cause: Segmentation Fault caused by container CUDA image and host driver mismatch.\n"
        "Resolution: Rolled back image version to CUDA 12.1-compatible tags."
    ),
    "oom": (
        "Incident ID: INC-2026-112\n"
        "Summary: vLLM container OOMKilled under heavy concurrent query loads.\n"
        "Root Cause: Exceeded GKE pod container memory allocation limits.\n"
        "Resolution: Scaled replicas out to distribute traffic and resized limits."
    ),
    "5xx_errors": (
        "Incident ID: INC-2026-319\n"
        "Summary: vLLM API layer returning HTTP 500 exceptions.\n"
        "Root Cause: Bug in python server template compilation causing execution failures.\n"
        "Resolution: Rolled back release to previous stable package version."
    ),
    "drift": (
        "Incident ID: INC-2026-512\n"
        "Summary: Compute node counts mismatch between desired and actual count.\n"
        "Root Cause: Manual adjustments made directly in Cloud Console bypassed Terraform.\n"
        "Resolution: Ran terraform plan/apply to reconcile node pool resource counts."
    )
}

class IncidentMemoryAgent(ADKAgent):
    """ADK 2.0 Agent responsible for querying and matching historical incident logs."""
    
    def __init__(self):
        instruction = (
            "You are the Incident Memory Agent. Your task is to query historical incident records "
            "and retrieve similar resolved cases to aid in diagnosing the current anomaly."
        )
        super().__init__(name="IncidentMemoryAgent", system_instruction=instruction)

    def run_fallback(self, state: Dict[str, Any]) -> Dict[str, Any]:
        category = state.get("issue_category", "general")
        logger.info(f"Querying historical incidents database for category: '{category}'")
        
        similar_case = HISTORICAL_INCIDENTS.get(
            category,
            "No matching historical incident found with similar signature."
        )
        
        return {
            "similar_historical_cases": similar_case
        }
