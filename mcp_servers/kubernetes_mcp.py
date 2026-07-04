from typing import List, Dict, Any
from mcp_servers.utils import get_telemetry_data

class KubernetesMCPServer:
    """MCP-style tool interface for Kubernetes clusters."""
    
    def get_k8s_events(self, issue: str) -> List[Dict[str, Any]]:
        """Queries cluster logs and events for issues like CrashLoopBackOff, OOMKilled, or failed scheduling."""
        return get_telemetry_data(issue, "k8s_events")
        
    def suggest_kubectl_command(self, command_type: str, resource: str = "vllm-server", replicas: int = None) -> Dict[str, Any]:
        """Suggests a kubectl command for remediation and indicates whether it's safe."""
        command_type = command_type.lower()
        if "rollout" in command_type or "undo" in command_type:
            cmd = f"kubectl rollout undo deployment/{resource}"
            return {
                "command": cmd,
                "is_destructive": False,
                "description": f"Rolls back the deployment '{resource}' to the previous revision.",
                "requires_approval": True
            }
        elif "scale" in command_type:
            target_replicas = replicas if replicas is not None else 4
            cmd = f"kubectl scale deployment {resource} --replicas={target_replicas}"
            return {
                "command": cmd,
                "is_destructive": False,
                "description": f"Scales deployment '{resource}' to {target_replicas} replicas.",
                "requires_approval": True
            }
        elif "describe" in command_type:
            cmd = f"kubectl describe pod {resource}"
            return {
                "command": cmd,
                "is_destructive": False,
                "description": f"Gathers troubleshooting metadata for pod or deployment '{resource}'.",
                "requires_approval": False
            }
        elif "get" in command_type:
            cmd = f"kubectl get pods -l app={resource}"
            return {
                "command": cmd,
                "is_destructive": False,
                "description": f"Lists active pods matching selector 'app={resource}'.",
                "requires_approval": False
            }
        elif "logs" in command_type:
            cmd = f"kubectl logs deployment/{resource} --tail=100"
            return {
                "command": cmd,
                "is_destructive": False,
                "description": f"Gathers stdout logs from deployment '{resource}'.",
                "requires_approval": False
            }
        else:
            return {
                "command": f"kubectl {command_type} {resource}",
                "is_destructive": True,
                "description": "Custom kubectl command. Considered potentially dangerous.",
                "requires_approval": True
            }
