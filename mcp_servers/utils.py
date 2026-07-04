import json
import logging
from pathlib import Path
from app.config import settings

logger = logging.getLogger(__name__)

def resolve_scenario(issue_text: str) -> str:
    """Matches the user issue keywords to a specific mock incident data file."""
    if not issue_text:
        return "baseline"
        
    issue_text = issue_text.lower()
    if "latency" in issue_text or "slow" in issue_text:
        return "high_latency.json"
    elif "restart" in issue_text or "crash" in issue_text or "loop" in issue_text:
        return "pod_crashloop.json"
    elif "oom" in issue_text or "out of memory" in issue_text or "memory" in issue_text:
        return "gpu_memory_pressure.json"
    elif "fail" in issue_text or "error" in issue_text or "500" in issue_text or "5xx" in issue_text:
        return "bad_deployment.json"
    elif "drift" in issue_text or "terraform" in issue_text or "node" in issue_text:
        return "terraform_resource_drift.json"
    return "baseline"

def get_telemetry_data(issue_text: str, source: str) -> dict:
    """Reads telemetry data, overlaying the active incident scenario if triggered."""
    scenario = resolve_scenario(issue_text)
    
    # Target baseline telemetry file
    base_file = settings.MOCK_DATA_DIR / "telemetry" / f"{source}.json"
    
    if not base_file.exists():
        logger.warning(f"Baseline telemetry file {base_file} not found. Returning default fallback structure.")
        if source in ["k8s_events", "github_deployments"]:
            return []
        elif source == "terraform_plan":
            return {"drift_detected": False, "resource_drift": []}
        return {}
        
    try:
        with open(base_file, "r") as f:
            data = json.load(f)
    except Exception as e:
        logger.error(f"Failed to parse base telemetry {base_file}: {e}")
        if source in ["k8s_events", "github_deployments"]:
            return []
        elif source == "terraform_plan":
            return {"drift_detected": False, "resource_drift": []}
        return {}
        
    if scenario == "baseline":
        return data
        
    # Read scenario overlay
    scenario_file = settings.MOCK_DATA_DIR / "incidents" / scenario
    if not scenario_file.exists():
        logger.warning(f"Scenario incident file {scenario_file} not found. Using baseline.")
        return data
        
    try:
        with open(scenario_file, "r") as f:
            overlay = json.load(f)
    except Exception as e:
        logger.error(f"Failed to parse scenario overlay {scenario_file}: {e}")
        return data
        
    # Extract the requested telemetry layer
    if source == "k8s_events" and "k8s_events" in overlay:
        return overlay["k8s_events"]
    elif source == "prometheus_metrics" and "prometheus_metrics" in overlay:
        return overlay["prometheus_metrics"]
    elif source == "vllm_metrics" and "vllm_metrics" in overlay:
        return overlay["vllm_metrics"]
    elif source == "github_deployments" and "github_deployments" in overlay:
        return overlay["github_deployments"]
    elif source == "terraform_plan" and "terraform_plan" in overlay:
        return overlay["terraform_plan"]
        
    return data
