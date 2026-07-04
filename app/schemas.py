from pydantic import BaseModel, Field
from typing import List, Optional

class DiagnoseRequest(BaseModel):
    issue: str = Field(..., description="The user query or infrastructure issue description.")
    environment: str = Field("prod", description="Target environment (e.g. prod, staging, dev).")
    allow_remediation: bool = Field(False, description="If True, permits the execution of safe remediation steps.")

class DiagnoseResponse(BaseModel):
    summary: str = Field(..., description="High-level summary of the diagnostic investigation.")
    probable_root_cause: str = Field(..., description="The identified root cause.")
    confidence: float = Field(..., description="Confidence score from 0.0 to 1.0.")
    evidence: List[str] = Field(..., description="Telemetry and log evidence gathered.")
    recommended_fix: str = Field(..., description="Proposed safe remediation steps.")
    requires_human_approval: bool = Field(True, description="Whether human approval is required.")
    safe_commands: List[str] = Field(default_factory=list, description="Allowlisted commands to apply the fix.")
    incident_report: str = Field(..., description="Markdown-formatted incident report.")
    severity: str = Field("LOW", description="Incident severity level: LOW, MEDIUM, HIGH, CRITICAL.")
    is_blocked: bool = Field(False, description="Whether the request was blocked by security guardrails.")
    security_reason: Optional[str] = Field(None, description="Reason for blocking, if applicable.")
