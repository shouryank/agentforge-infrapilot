from typing import List, Dict, Any
from mcp_servers.utils import get_telemetry_data

class GitHubMCPServer:
    """MCP-style tool interface for GitHub deployment logs."""
    
    def get_github_deployments(self, issue: str) -> List[Dict[str, Any]]:
        """Queries repository history to correlate recent code or configuration updates with the incident start time."""
        return get_telemetry_data(issue, "github_deployments")
