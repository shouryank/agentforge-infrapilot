from typing import Dict, Any
from mcp_servers.utils import get_telemetry_data

class TerraformMCPServer:
    """MCP-style tool interface for Terraform state plans and drift analysis."""
    
    def get_terraform_plan(self, issue: str) -> Dict[str, Any]:
        """Queries local state logs and plan outputs to detect configuration drift (e.g. reduced GPU nodes)."""
        return get_telemetry_data(issue, "terraform_plan")
        
    def suggest_terraform_command(self, command_type: str) -> Dict[str, Any]:
        """Suggests a Terraform shell command for execution and indicates safety params."""
        command_type = command_type.lower()
        if "plan" in command_type:
            return {
                "command": "terraform plan -out=tfplan",
                "is_destructive": False,
                "description": "Generates a speculative plan showing drift reconciliations.",
                "requires_approval": False
            }
        elif "apply" in command_type:
            return {
                "command": "terraform apply -auto-approve tfplan",
                "is_destructive": False,
                "description": "Applies spec plan, synchronizing resources back to desired state.",
                "requires_approval": True
            }
        else:
            return {
                "command": f"terraform {command_type}",
                "is_destructive": True,
                "description": "Custom terraform action. Potential risk of resource recreation.",
                "requires_approval": True
            }
        
# Expose empty init for the module
