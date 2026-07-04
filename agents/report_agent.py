import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class ReportAgent:
    """Agent responsible for structuring the final diagnostic Markdown incident report."""
    
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("Generating final incident diagnostic report.")
        
        issue = state.get("issue", "")
        summary = state.get("summary", "No summary available.")
        root_cause = state.get("probable_root_cause", "N/A")
        confidence = state.get("confidence", 0.0)
        evidence = state.get("evidence", [])
        severity = state.get("severity", "LOW")
        recommended_fix = state.get("recommended_fix", "N/A")
        approval_required = state.get("requires_human_approval", True)
        commands = state.get("safe_commands", [])
        execution_log = state.get("remediation_log", "N/A")
        is_blocked = state.get("is_blocked", False)
        block_reason = state.get("security_reason", "")
        
        similar_cases = state.get("similar_historical_cases", "N/A")
        timeline = state.get("incident_timeline", [])
        
        # Color coding for severity alert
        sev_badge = f"**{severity}**"
        if severity == "CRITICAL":
            sev_badge = "🔴 **CRITICAL**"
        elif severity == "HIGH":
            sev_badge = "🟠 **HIGH**"
        elif severity == "MEDIUM":
            sev_badge = "🟡 **MEDIUM**"
        else:
            sev_badge = "🟢 **LOW**"
            
        evidence_lines = "\n".join([f"- {ev}" for ev in evidence]) if evidence else "- No telemetry evidence gathered."
        timeline_lines = "\n".join([f"- {step}" for step in timeline]) if timeline else "- No chronological sequence reconstructed."
        cmd_lines = "\n".join([f"  ```bash\n  {cmd}\n  ```" for cmd in commands]) if commands else "  *(None)*"
        
        if is_blocked:
            report = f"""# ⚠️ SECURITY AUDIT FAIL: REGULATION BREACH

## Security Incident Details
- **User Issue Input**: `{issue}`
- **Security Audit Status**: ❌ **BLOCKED**
- **Violation Reason**: `{block_reason}`

> [!CAUTION]
> This request or remediation commands have violated the AgentForge security policy. Execution has been terminated. No tools were dispatched.
"""
        else:
            report = f"""# 🛠️ INFRASTRUCTURE INCIDENT DIAGNOSTIC REPORT

## General Info
- **Incident Status**: Closed (Remediated) or Investigated
- **Assigned Severity**: {sev_badge}
- **Diagnosis Confidence**: `{confidence * 100:.1f}%`

## Executive Summary
{summary}

## Incident Timeline (Sequence of Events)
{timeline_lines}

## Telemetry Evidence & Findings
{evidence_lines}

## Root Cause Analysis
> [!IMPORTANT]
> **Probable Root Cause**: {root_cause}

### Historical Case Memory Match
```
{similar_cases}
```

## Remediation Plan
- **Recommended Action**: {recommended_fix}
- **Safe Commands (Allowlisted)**:
{cmd_lines}
- **Approval Gate**: Human approval required = `{approval_required}`
- **Execution Log Status**: `{execution_log}`

## Preventative Actions
1. **Automate Scaling Policy**: Integrate HPA rules matching GPU node allocation.
2. **Pre-deployment Verification**: Enforce CUDA compat validations in the CI/CD pipeline before building base images.
3. **Drift Detection**: Set up automated alarms for Terraform state discrepancies.
"""

        logger.info("Incident report compiled successfully.")
        return {
            "incident_report": report.strip()
        }
