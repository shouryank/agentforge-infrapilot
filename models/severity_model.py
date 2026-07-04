import torch
import torch.nn as nn
from typing import List

class SeverityClassifier(nn.Module):
    """Small Multilayer Perceptron for AI Infrastructure Incident Severity Classification."""
    
    def __init__(self):
        super(SeverityClassifier, self).__init__()
        self.network = nn.Sequential(
            nn.Linear(7, 16),
            nn.ReLU(),
            nn.Linear(16, 8),
            nn.ReLU(),
            nn.Linear(8, 4)  # 4 Classes: 0: LOW, 1: MEDIUM, 2: HIGH, 3: CRITICAL
        )
        
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.network(x)

def rule_based_fallback(features: List[float]) -> str:
    """Fallback rule-based severity classifier in case PyTorch weights are missing.
    
    Features layout:
    [latency_p95, error_rate, gpu_memory_utilization, queue_length, pod_restart_count, deployment_recent, terraform_drift_detected]
    """
    latency, error_rate, gpu_mem, queue, restarts, deployment, drift = features
    
    # CRITICAL: High restart counts or high error rate
    if restarts >= 2 or error_rate > 0.5:
        return "CRITICAL"
        
    # HIGH: High latency or GPU OOM pressure
    if latency > 2.0 or gpu_mem > 0.95 or queue > 30:
        return "HIGH"
        
    # MEDIUM: Config changes or drift, or minor errors
    if drift > 0.5 or error_rate > 0.02 or latency > 0.5:
        return "MEDIUM"
        
    return "LOW"

def get_severity_label(class_idx: int) -> str:
    mapping = {0: "LOW", 1: "MEDIUM", 2: "HIGH", 3: "CRITICAL"}
    return mapping.get(class_idx, "LOW")
