import sys
import argparse
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from orchestration.graph import app_graph

def run_cli_diagnose(issue: str, environment: str, allow_remediation: bool):
    """Executes the diagnostic graph and prints structured results to console."""
    print("=" * 60)
    print("AgentForge InfraPilot CLI Diagnostic Engine".center(60))
    print("=" * 60)
    print(f"[*] Input Issue: '{issue}'")
    print(f"[*] Environment: {environment}")
    print(f"[*] Allow Remediation: {allow_remediation}")
    print("[-] Running diagnosis. Please wait...")
    print("-" * 60)
    
    # Initialize state
    initial_state = {
        "issue": issue,
        "environment": environment,
        "allow_remediation": allow_remediation,
        "is_blocked": False,
        "security_reason": "",
        "security_decision": "",
        "issue_category": "general",
        "selected_agents": [],
        "k8s_findings": {},
        "prometheus_findings": {},
        "vllm_findings": {},
        "github_findings": {},
        "terraform_findings": {},
        "evidence_k8s": [],
        "evidence_prometheus": [],
        "evidence_vllm": [],
        "evidence_github": [],
        "evidence_terraform": [],
        "evidence": [],
        "probable_root_cause": "",
        "confidence": 0.0,
        "summary": "",
        "classifier_features": [0.0]*7,
        "severity": "LOW",
        "recommended_fix": "",
        "safe_commands": [],
        "requires_human_approval": True,
        "remediation_log": "",
        "similar_historical_cases": "",
        "incident_timeline": [],
        "incident_report": ""
    }
    
    try:
        # Run graph
        final_state = app_graph.invoke(initial_state)
        
        # Display results
        if final_state.get("is_blocked"):
            print("\033[91m[❌] REQUEST BLOCKED BY SECURITY GUARDRAILS\033[0m")
            print(f"Reason: {final_state.get('security_reason')}")
            print("=" * 60)
            return
            
        print("\033[92m[✓] DIAGNOSIS COMPLETED\033[0m")
        print(f"Severity Level: {final_state.get('severity')}")
        print(f"Diagnosis Confidence: {final_state.get('confidence') * 100:.1f}%")
        print(f"Root Cause: {final_state.get('probable_root_cause')}")
        print(f"Recommended Fix: {final_state.get('recommended_fix')}")
        print(f"Safe Commands Suggested: {final_state.get('safe_commands')}")
        print(f"Remediation Log: {final_state.get('remediation_log')}")
        print("-" * 60)
        print("Final Report Summary:")
        print(final_state.get("incident_report"))
        print("=" * 60)
        
    except Exception as e:
        print(f"\033[91m[Error] Execution failed: {e}\033[0m", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AgentForge InfraPilot CLI Tool")
    parser.add_argument("--issue", type=str, required=True, help="Description of the incident or issue")
    parser.add_argument("--env", type=str, default="prod", help="Infrastructure environment (prod, staging, dev)")
    parser.add_argument("--allow-remediation", action="store_true", help="Permit auto-remediation command simulation")
    
    args = parser.parse_args()
    run_cli_diagnose(args.issue, args.env, args.allow_remediation)
