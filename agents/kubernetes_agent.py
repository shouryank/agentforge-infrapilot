import logging
from typing import Dict, Any
from agents.base import ADKAgent
from mcp_servers.kubernetes_mcp import KubernetesMCPServer

logger = logging.getLogger(__name__)

class KubernetesAgent(ADKAgent):
    """ADK 2.0 Agent responsible for Kubernetes cluster event analysis."""
    
    def __init__(self):
        mcp = KubernetesMCPServer()
        instruction = (
            "You are the Kubernetes Agent. Your job is to check cluster logs and events "
            "for abnormal pod states, container terminations, scheduling failures, or OOM events."
        )
        super().__init__(name="KubernetesAgent", system_instruction=instruction, tools=[mcp.get_k8s_events])
        self.mcp = mcp

    def run_fallback(self, state: Dict[str, Any]) -> Dict[str, Any]:
        selected = state.get("selected_agents", [])
        if "kubernetes_agent" not in selected:
            logger.info("KubernetesAgent skipped (not selected by Coordinator)")
            return {}
            
        issue = state.get("issue", "")
        events = self.mcp.get_k8s_events(issue)
        
        evidence = []
        abnormalities_detected = False
        restarts = 0
        
        for ev in events:
            ev_type = ev.get("type", "Normal")
            ev_reason = ev.get("reason", "")
            ev_msg = ev.get("message", "")
            pod = ev.get("pod", "unknown-pod")
            
            # Format evidence string
            evidence.append(f"K8s Event [{ev_type}] on Pod {pod}: {ev_reason} - {ev_msg}")
            
            if ev_type == "Warning" or ev_reason in ["OOMKilled", "Failed", "BackOff", "Evicted"]:
                abnormalities_detected = True
                if "exit code 139" in ev_msg.lower() or "back-off restarting" in ev_msg.lower():
                    restarts = max(restarts, 3) # Assume multiple restarts if backoff
                elif "oomkilled" in ev_msg.lower():
                    restarts = max(restarts, 1)
                    
        findings = {
            "k8s_findings": {
                "events_count": len(events),
                "abnormalities_detected": abnormalities_detected,
                "max_restarts_observed": restarts,
                "summary": "Kubernetes cluster reported issues" if abnormalities_detected else "Kubernetes events indicate healthy pods"
            },
            "evidence_k8s": evidence
        }
        return findings
