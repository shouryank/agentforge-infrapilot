import torch
import logging
from pathlib import Path
from langgraph.graph import StateGraph, END
from orchestration.state import AgentState
from agents import (
    SecurityAgent, CoordinatorAgent, KubernetesAgent,
    PrometheusAgent, VllmAgent, GitHubAgent, TerraformAgent,
    RootCauseAgent, RemediationAgent, ReportAgent,
    IncidentMemoryAgent, IncidentTimelineAgent
)
from models.severity_model import SeverityClassifier, rule_based_fallback, get_severity_label

logger = logging.getLogger(__name__)

# Initialize agent instances
security_agent = SecurityAgent()
coordinator_agent = CoordinatorAgent()
k8s_agent = KubernetesAgent()
prometheus_agent = PrometheusAgent()
vllm_agent = VllmAgent()
github_agent = GitHubAgent()
terraform_agent = TerraformAgent()
root_cause_agent = RootCauseAgent()
remediation_agent = RemediationAgent()
report_agent = ReportAgent()
memory_agent = IncidentMemoryAgent()
timeline_agent = IncidentTimelineAgent()

# Preload PyTorch Classifier weights globally on app startup
GLOBAL_CLASSIFIER = None
MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "severity_model.pth"

if MODEL_PATH.exists():
    try:
        GLOBAL_CLASSIFIER = SeverityClassifier()
        GLOBAL_CLASSIFIER.load_state_dict(torch.load(MODEL_PATH, weights_only=True))
        GLOBAL_CLASSIFIER.eval()
        logger.info("PyTorch Severity Classifier preloaded successfully.")
    except Exception as e:
        logger.error(f"Failed to preload PyTorch classifier model: {e}")
else:
    logger.warning("PyTorch weights file not found on startup. Falling back to rule-based classification.")

# Helper execution functions for LangGraph nodes
def node_security(state: AgentState) -> dict:
    return security_agent.run(state)

def node_coordinator(state: AgentState) -> dict:
    return coordinator_agent.run(state)

def node_k8s(state: AgentState) -> dict:
    return k8s_agent.run(state)

def node_prometheus(state: AgentState) -> dict:
    return prometheus_agent.run(state)

def node_vllm(state: AgentState) -> dict:
    return vllm_agent.run(state)

def node_github(state: AgentState) -> dict:
    return github_agent.run(state)

def node_terraform(state: AgentState) -> dict:
    return terraform_agent.run(state)

def node_memory(state: AgentState) -> dict:
    return memory_agent.run(state)

def node_timeline(state: AgentState) -> dict:
    return timeline_agent.run(state)

def node_root_cause(state: AgentState) -> dict:
    return root_cause_agent.run(state)

def node_severity_classifier(state: AgentState) -> dict:
    """Invokes the preloaded PyTorch severity MLP model or falls back if weights are missing."""
    features = state.get("classifier_features", [0.0] * 7)
    severity_str = "LOW"
    
    if GLOBAL_CLASSIFIER is not None:
        try:
            with torch.no_grad():
                inputs = torch.tensor([features], dtype=torch.float32)
                outputs = GLOBAL_CLASSIFIER(inputs)
                _, pred = torch.max(outputs, 1)
                severity_idx = pred.item()
                severity_str = get_severity_label(severity_idx)
            logger.info(f"Preloaded PyTorch Neural Net classified incident severity as: {severity_str}")
        except Exception as e:
            logger.error(f"Preloaded PyTorch inference crashed: {e}. Executing rule-based fallback.")
            severity_str = rule_based_fallback(features)
    else:
        logger.warning("PyTorch model not preloaded. Running rule-based fallback.")
        severity_str = rule_based_fallback(features)
        
    return {"severity": severity_str}

def node_remediation(state: AgentState) -> dict:
    return remediation_agent.run(state)

def node_report(state: AgentState) -> dict:
    return report_agent.run(state)

# Conditional router for safety
def route_after_security(state: AgentState):
    if state.get("is_blocked", False):
        return "blocked"
    return "allowed"

# Construct LangGraph StateGraph
workflow = StateGraph(AgentState)

# Register Nodes
workflow.add_node("security", node_security)
workflow.add_node("coordinator", node_coordinator)
workflow.add_node("k8s_investigation", node_k8s)
workflow.add_node("prometheus_investigation", node_prometheus)
workflow.add_node("vllm_investigation", node_vllm)
workflow.add_node("github_investigation", node_github)
workflow.add_node("terraform_investigation", node_terraform)
workflow.add_node("memory_lookup", node_memory)
workflow.add_node("timeline_builder", node_timeline)
workflow.add_node("root_cause", node_root_cause)
workflow.add_node("severity_classifier", node_severity_classifier)
workflow.add_node("remediation", node_remediation)
workflow.add_node("report", node_report)

# Establish Entrypoint
workflow.set_entry_point("security")

# Add security branch
workflow.add_conditional_edges(
    "security",
    route_after_security,
    {
        "blocked": "report",  # Skip coordinators and tools, go to report
        "allowed": "coordinator"
    }
)

# Connect coordinator to parallel investigator and memory nodes
workflow.add_edge("coordinator", "k8s_investigation")
workflow.add_edge("coordinator", "prometheus_investigation")
workflow.add_edge("coordinator", "vllm_investigation")
workflow.add_edge("coordinator", "github_investigation")
workflow.add_edge("coordinator", "terraform_investigation")
workflow.add_edge("coordinator", "memory_lookup")

# Merge investigators and memory lookup into root cause node (fan-in join)
workflow.add_edge("k8s_investigation", "root_cause")
workflow.add_edge("prometheus_investigation", "root_cause")
workflow.add_edge("vllm_investigation", "root_cause")
workflow.add_edge("github_investigation", "root_cause")
workflow.add_edge("terraform_investigation", "root_cause")
workflow.add_edge("memory_lookup", "root_cause")

# Sequential diagnosis and timeline chain
workflow.add_edge("root_cause", "severity_classifier")
workflow.add_edge("severity_classifier", "timeline_builder")
workflow.add_edge("timeline_builder", "remediation")
workflow.add_edge("remediation", "report")
workflow.add_edge("report", END)

# Compile LangGraph Orchestration Graph
app_graph = workflow.compile()
