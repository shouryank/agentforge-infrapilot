import logging
from typing import Dict, Any
from agents.base import ADKAgent
from mcp_servers.github_mcp import GitHubMCPServer

logger = logging.getLogger(__name__)

class GitHubAgent(ADKAgent):
    """ADK 2.0 Agent responsible for correlating deployment rollouts with incident timelines."""
    
    def __init__(self):
        mcp = GitHubMCPServer()
        instruction = (
            "You are the GitHub Agent. Your job is to fetch the deployment release log "
            "and identify if a recent commit, tag change, or configuration push triggered the incident."
        )
        super().__init__(name="GitHubAgent", system_instruction=instruction, tools=[mcp.get_github_deployments])
        self.mcp = mcp

    def run_fallback(self, state: Dict[str, Any]) -> Dict[str, Any]:
        selected = state.get("selected_agents", [])
        if "github_agent" not in selected:
            logger.info("GitHubAgent skipped (not selected by Coordinator)")
            return {}
            
        issue = state.get("issue", "")
        deployments = self.mcp.get_github_deployments(issue)
        
        evidence = []
        recent_deployment = False
        deploy_info = {}
        
        # Sort or process deployments
        if deployments:
            recent_deployment = True
            latest = deployments[0]
            deploy_info = {
                "tag": latest.get("tag", "unknown"),
                "commit": latest.get("commit", "unknown"),
                "timestamp": latest.get("timestamp", ""),
                "description": latest.get("description", "")
            }
            evidence.append(
                f"GitHub Deployment: Found recent release {deploy_info['tag']} ({deploy_info['commit']}) "
                f"at {deploy_info['timestamp']}. Details: {deploy_info['description']}"
            )
        else:
            evidence.append("GitHub Deployment: No recent deployments correlated with this incident timeframe.")
            
        findings = {
            "github_findings": {
                "recent_deployment_found": recent_deployment,
                "latest_deployment": deploy_info
            },
            "evidence_github": evidence
        }
        return findings
