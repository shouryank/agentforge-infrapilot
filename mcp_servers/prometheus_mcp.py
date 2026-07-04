from typing import Dict, Any
from mcp_servers.utils import get_telemetry_data

class PrometheusMCPServer:
    """MCP-style tool interface for Prometheus metrics."""
    
    def get_prometheus_metrics(self, issue: str) -> Dict[str, Any]:
        """Queries metrics dashboard for p95 latency, error rates, CPU, and GPU utilization."""
        return get_telemetry_data(issue, "prometheus_metrics")
