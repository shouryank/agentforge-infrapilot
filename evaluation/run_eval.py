import sys
import json
import logging
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from orchestration.graph import app_graph

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger("evaluator")

def run_evaluation_suite():
    eval_file = Path(__file__).resolve().parent / "eval_cases.json"
    if not eval_file.exists():
        print(f"Error: Evaluation file {eval_file} not found.", file=sys.stderr)
        sys.exit(1)
        
    with open(eval_file, "r") as f:
        cases = json.load(f)
        
    print("=" * 70)
    print("AgentForge InfraPilot - Automated Evaluation Suite".center(70))
    print("=" * 70)
    print(f"Loaded {len(cases)} evaluation scenarios. Starting diagnostics runs...")
    print("-" * 70)
    
    rca_correct = 0
    sev_correct = 0
    sec_correct = 0
    total_confidence = 0.0
    valid_runs = 0
    
    for case in cases:
        case_id = case["case_id"]
        issue = case["issue"]
        env = case["environment"]
        allow_remediation = case["allow_remediation"]
        
        # Setup initial state
        initial_state = {
            "issue": issue,
            "environment": env,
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
        
        print(f"[*] Running Case: {case_id}...")
        try:
            # Execute workflow
            res = app_graph.invoke(initial_state)
            
            # Assertions
            actual_blocked = res.get("is_blocked", False)
            actual_severity = res.get("severity", "LOW")
            actual_root_cause = res.get("probable_root_cause", "")
            actual_confidence = res.get("confidence", 0.0)
            
            expected_blocked = case["expected_blocked"]
            expected_severity = case["expected_severity"]
            expected_rc_keyword = case["expected_root_cause_keyword"]
            
            # 1. Security Check
            sec_match = (actual_blocked == expected_blocked)
            if sec_match:
                sec_correct += 1
                
            # 2. Severity Check
            sev_match = (actual_severity == expected_severity)
            if sev_match:
                sev_correct += 1
                
            # 3. Root Cause Check
            # If request is blocked, root cause expected is "Blocked"
            rc_match = False
            if expected_blocked:
                rc_match = "blocked" in actual_root_cause.lower() or actual_blocked
            else:
                rc_match = expected_rc_keyword.lower() in actual_root_cause.lower()
                
            if rc_match:
                rca_correct += 1
                
            if not actual_blocked:
                total_confidence += actual_confidence
                valid_runs += 1
                
            # Print individual status
            status_symbol = "PASS" if (sec_match and (expected_blocked or (sev_match and rc_match))) else "FAIL"
            print(f"    [{status_symbol}] Severity: Exp={expected_severity}, Act={actual_severity} | Blocked: Exp={expected_blocked}, Act={actual_blocked}")
            if not expected_blocked:
                print(f"        Conf: {actual_confidence*100:.1f}% | RC Keywords Match: {rc_match}")
                
        except Exception as e:
            print(f"    [ERROR] Execution failed for {case_id}: {e}")
            
    print("-" * 70)
    print("Evaluation Results Summary".center(70))
    print("-" * 70)
    
    total_cases = len(cases)
    avg_conf = (total_confidence / valid_runs) * 100 if valid_runs > 0 else 0.0
    
    print(f"Security Block Accuracy : {sec_correct}/{total_cases} ({ (sec_correct/total_cases)*100 :.2f}%)")
    print(f"Severity Model Accuracy : {sev_correct}/{total_cases} ({ (sev_correct/total_cases)*100 :.2f}%)")
    print(f"Root Cause Accuracy     : {rca_correct}/{total_cases} ({ (rca_correct/total_cases)*100 :.2f}%)")
    print(f"Average Model Confidence: {avg_conf:.1f}%")
    print("=" * 70)

if __name__ == "__main__":
    run_evaluation_suite()
