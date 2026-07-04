from typing import TypedDict, List, Dict, Any, Optional

class AgentState(TypedDict):
    """The workflow state carried between agents in the LangGraph orchestration."""
    
    # User inputs
    issue: str
    environment: str
    allow_remediation: bool
    
    # Security audit flags
    is_blocked: bool
    security_reason: str
    security_decision: str
    
    # Routing and classification
    issue_category: str
    selected_agents: List[str]
    
    # Intermediate findings (populated by investigation agents)
    k8s_findings: Dict[str, Any]
    prometheus_findings: Dict[str, Any]
    vllm_findings: Dict[str, Any]
    github_findings: Dict[str, Any]
    terraform_findings: Dict[str, Any]
    
    evidence_k8s: List[str]
    evidence_prometheus: List[str]
    evidence_vllm: List[str]
    evidence_github: List[str]
    evidence_terraform: List[str]
    
    # Aggregated diagnosis
    evidence: List[str]
    probable_root_cause: str
    confidence: float
    summary: str
    
    # Neural Network Severity inputs & predictions
    classifier_features: List[float]
    severity: str
    
    # Remediation plan
    recommended_fix: str
    safe_commands: List[str]
    requires_human_approval: bool
    remediation_log: str
    
    # Timeline and Historical Case Memory
    similar_historical_cases: str
    incident_timeline: List[str]
    
    # Final markdown output
    incident_report: str

