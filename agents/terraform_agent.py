import logging
from typing import Dict, Any
from agents.base import ADKAgent
from mcp_servers.terraform_mcp import TerraformMCPServer

logger = logging.getLogger(__name__)

class TerraformAgent(ADKAgent):
    """ADK 2.0 Agent responsible for Terraform configuration and state drift detection."""
    
    def __init__(self):
        mcp = TerraformMCPServer()
        instruction = (
            "You are the Terraform Agent. Your job is to analyze Terraform plans and "
            "determine if the local cloud configuration has drifted from the declared state."
        )
        super().__init__(name="TerraformAgent", system_instruction=instruction, tools=[mcp.get_terraform_plan])
        self.mcp = mcp

    def run_fallback(self, state: Dict[str, Any]) -> Dict[str, Any]:
        selected = state.get("selected_agents", [])
        if "terraform_agent" not in selected:
            logger.info("TerraformAgent skipped (not selected by Coordinator)")
            return {}
            
        issue = state.get("issue", "")
        plan = self.mcp.get_terraform_plan(issue)
        
        drift_detected = plan.get("drift_detected", False)
        drifts = plan.get("resource_drift", [])
        
        evidence = []
        if drift_detected:
            for d in drifts:
                r_id = d.get("resource_id", "unknown-resource")
                attr = d.get("attribute", "")
                exp = d.get("expected", "")
                act = d.get("actual", "")
                details = d.get("details", "")
                evidence.append(
                    f"Terraform Drift: Resource '{r_id}' has drifted. Attribute '{attr}' expected {exp}, actual {act}. Details: {details}"
                )
        else:
            evidence.append("Terraform State: Desired state matches actual cloud infrastructure configuration. No drift detected.")
            
        findings = {
            "terraform_findings": {
                "drift_detected": drift_detected,
                "drifts": drifts
            },
            "evidence_terraform": evidence
        }
        return findings
