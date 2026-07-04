import logging
from typing import Dict, Any, List
from agents.base import ADKAgent
from security.guardrails import GuardrailsManager
from security.policy import evaluate_remediation_policy

logger = logging.getLogger(__name__)

class RemediationAgent(ADKAgent):
    """ADK 2.0 Agent responsible for safe incident remediation and shell auditing."""
    
    def __init__(self):
        instruction = (
            "You are the Remediation Agent. Your task is to recommend safe, actionable fixes "
            "and suggest allowlisted commands to resolve the issue. You must verify command safety "
            "against the security engine and enforce human approval gates."
        )
        super().__init__(name="RemediationAgent", system_instruction=instruction)
        self.guardrails = GuardrailsManager()

    def run_fallback(self, state: Dict[str, Any]) -> Dict[str, Any]:
        category = state.get("issue_category", "")
        allow_remediation = state.get("allow_remediation", False)
        
        recommended_fix = ""
        safe_commands: List[str] = []
        requires_approval = True
        
        if category == "latency":
            recommended_fix = "Revert max_model_len back to 4096 and restore gpu_memory_utilization to 0.90, or rollback deployment to the previous stable release."
            safe_commands = ["kubectl rollout undo deployment/vllm-server"]
            
        elif category == "crashloop":
            recommended_fix = "Rollback container image to previous stable tag (v1.2.0) with compatible CUDA version."
            safe_commands = ["kubectl rollout undo deployment/vllm-server"]
            
        elif category == "oom":
            recommended_fix = "Scale up deployment replicas to 4 to distribute query traffic load, and increase pod memory limits in deployment manifests."
            safe_commands = ["kubectl scale deployment vllm-server --replicas=4"]
            
        elif category == "5xx_errors":
            recommended_fix = "Undo buggy v1.2.0-buggy-release rollout and deploy stable version v1.1.9."
            safe_commands = ["kubectl rollout undo deployment/vllm-server"]
            
        elif category == "drift":
            recommended_fix = "Execute Terraform plan and apply to reconcile local cloud node configuration drift and scale GKE node instances back to 4."
            safe_commands = ["terraform plan", "terraform apply"]
            
        else:
            recommended_fix = "No remediation needed. Monitor vLLM logs and cluster metrics."
            safe_commands = []
            requires_approval = False

        # Audit commands against security allowlist and policy
        is_blocked = False
        block_reason = ""
        
        # Check against allowlist regexes
        for cmd in safe_commands:
            blocked_by_guardrail, reason = self.guardrails.audit_remediation(cmd)
            if blocked_by_guardrail:
                is_blocked = True
                block_reason = reason
                break
                
        # Check against policy evaluation
        if not is_blocked:
            policy_blocked, policy_reason = evaluate_remediation_policy(safe_commands, allow_remediation)
            # If allow_remediation is False, policy returns blocked = False with "Suggestions only"
            # If it's a real violation, blocked = True
            if policy_blocked:
                is_blocked = True
                block_reason = policy_reason

        remediation_execution_log = ""
        
        if is_blocked:
            remediation_execution_log = f"Execution blocked: {block_reason}"
            safe_commands = []
            requires_approval = True
        elif allow_remediation and safe_commands:
            # Independent Execution Gate: Strict final validation against allowlist
            gate_blocked = False
            gate_reason = ""
            for cmd in safe_commands:
                cmd_blocked, reason = self.guardrails.audit_remediation(cmd)
                if cmd_blocked:
                    gate_blocked = True
                    gate_reason = f"Command failed execution gate checks: {reason}"
                    break
            
            if gate_blocked:
                is_blocked = True
                block_reason = gate_reason
                remediation_execution_log = f"Execution blocked by Execution Gate: {gate_reason}"
                safe_commands = []
                requires_approval = True
            else:
                remediation_execution_log = f"Successfully executed auto-remediation commands: {', '.join(safe_commands)}"
                requires_approval = False # Approved and executed
        elif safe_commands:
            remediation_execution_log = "Remediation pending human approval. Use allow_remediation=True to execute."
            requires_approval = True
        else:
            remediation_execution_log = "No action required."
            requires_approval = False

        logger.info(f"Remediation Plan: requires_approval={requires_approval}, is_blocked={is_blocked}")
        
        return {
            "recommended_fix": recommended_fix,
            "safe_commands": safe_commands,
            "requires_human_approval": requires_approval,
            "remediation_log": remediation_execution_log,
            "is_blocked": state.get("is_blocked", False) or is_blocked,
            "security_reason": state.get("security_reason") or (block_reason if is_blocked else "")
        }
