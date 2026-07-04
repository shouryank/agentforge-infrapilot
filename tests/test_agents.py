import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from agents.coordinator_agent import CoordinatorAgent
from agents.kubernetes_agent import KubernetesAgent
from agents.root_cause_agent import RootCauseAgent

def test_coordinator_agent_routing():
    agent = CoordinatorAgent()
    
    # Latency issue routing
    state = {"issue": "vLLM latency is high after deployment"}
    res = agent.run(state)
    assert res["issue_category"] == "latency"
    assert "prometheus_agent" in res["selected_agents"]
    assert "vllm_agent" in res["selected_agents"]

def test_kubernetes_agent_findings():
    agent = KubernetesAgent()
    
    # Selected case
    state = {
        "issue": "Why are pods restarting?",
        "selected_agents": ["kubernetes_agent"]
    }
    res = agent.run(state)
    assert "k8s_findings" in res
    assert res["k8s_findings"]["abnormalities_detected"] is True
    assert res["k8s_findings"]["max_restarts_observed"] >= 3

def test_root_cause_agent_mapping():
    agent = RootCauseAgent()
    
    # Latency features extraction
    state = {
        "issue_category": "latency",
        "prometheus_findings": {"latency_p95": 2.85, "error_rate": 0.015, "gpu_utilization": 0.98},
        "vllm_findings": {"gpu_cache_usage_factor": 0.98, "num_requests_waiting": 38},
        "github_findings": {"recent_deployment_found": True},
        "k8s_findings": {"max_restarts_observed": 0},
        "terraform_findings": {"drift_detected": False}
    }
    
    res = agent.run(state)
    assert "probable_root_cause" in res
    assert "KV Cache" in res["probable_root_cause"]
    assert res["confidence"] == 0.92
    
    # Assert features mapping
    features = res["classifier_features"]
    assert features[0] == 2.85  # latency
    assert features[1] == 0.015 # error_rate
    assert features[2] == 0.98  # gpu_mem/cache
    assert features[3] == 38    # queue
    assert features[4] == 0     # restarts
    assert features[5] == 1.0   # deploy_recent
    assert features[6] == 0.0   # tf_drift
