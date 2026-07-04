import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from mcp_servers.kubernetes_mcp import KubernetesMCPServer
from mcp_servers.prometheus_mcp import PrometheusMCPServer
from mcp_servers.vllm_mcp import VllmMCPServer
from mcp_servers.terraform_mcp import TerraformMCPServer

def test_kubernetes_mock_events():
    server = KubernetesMCPServer()
    
    # Baseline scenario
    baseline_events = server.get_k8s_events("healthy status")
    assert len(baseline_events) > 0
    assert baseline_events[0]["type"] == "Normal"
    
    # Crashloop scenario
    crash_events = server.get_k8s_events("Why are pods restarting?")
    assert len(crash_events) > 0
    assert any("exit code 139" in ev["message"] for ev in crash_events)

def test_prometheus_metrics():
    server = PrometheusMCPServer()
    
    # Latency scenario metrics
    latency_metrics = server.get_prometheus_metrics("vLLM latency is high after deployment")
    assert latency_metrics["latency_p95"] > 2.0
    assert latency_metrics["gpu_utilization"] == 0.98

def test_vllm_mock_telemetry():
    server = VllmMCPServer()
    
    # OOM scenario metrics
    oom_metrics = server.get_vllm_metrics("Why are requests failing with out of memory?")
    assert oom_metrics["gpu_cache_usage_factor"] == 1.0
    assert oom_metrics["num_requests_waiting"] > 100

def test_terraform_drift_metrics():
    server = TerraformMCPServer()
    
    # Drift scenario
    drift_plan = server.get_terraform_plan("Resource drift in production cluster")
    assert drift_plan["drift_detected"] is True
    assert len(drift_plan["resource_drift"]) > 0
    assert drift_plan["resource_drift"][0]["resource_id"] == "google_container_node_pool.gpu_pool"
