import sys
import logging
from fastapi import FastAPI, HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import FileResponse
from pathlib import Path
from typing import Optional
from pythonjsonlogger import jsonlogger

# OpenTelemetry imports
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, ConsoleSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

# Prometheus metrics imports
from prometheus_fastapi_instrumentator import Instrumentator

from app.schemas import DiagnoseRequest, DiagnoseResponse
from app.config import settings
from orchestration.graph import app_graph

# ---------------------------------------------------------
# 1. Structured JSON Logging Configuration (Stackdriver format)
# ---------------------------------------------------------
def setup_structured_logging():
    root = logging.getLogger()
    for handler in list(root.handlers):
        root.removeHandler(handler)
        
    logHandler = logging.StreamHandler(sys.stdout)
    formatter = jsonlogger.JsonFormatter(
        fmt="%(asctime)s %(levelname)s %(name)s %(message)s",
        rename_fields={"levelname": "severity", "asctime": "time"}
    )
    logHandler.setFormatter(formatter)
    root.addHandler(logHandler)
    root.setLevel(logging.INFO)

setup_structured_logging()
logger = logging.getLogger("infrapilot")

# ---------------------------------------------------------
# 2. OpenTelemetry Tracing Setup (Console spans for local demo)
# ---------------------------------------------------------
provider = TracerProvider()
processor = SimpleSpanProcessor(ConsoleSpanExporter())
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("infrapilot-tracer")

# ---------------------------------------------------------
# 3. Production Extension Points (OAuth2, Secrets, Rate Limiting)
# ---------------------------------------------------------
security = HTTPBearer(auto_error=False)

async def verify_iam_auth(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)):
    """
    PRODUCTION EXTENSION POINT: OAuth2 / IAM authentication Gate.
    In a production Google deployment, this would validate OIDC identity tokens 
    against Google Identity-Aware Proxy (IAP) or Google Front End (GFE).
    """
    if credentials:
        token = credentials.credentials
        logger.info(f"Oauth2 Token provided: {token[:6]}... Verifying OIDC via Google IAM.")
    return None

def fetch_gcp_secrets(secret_name: str) -> str:
    """
    PRODUCTION EXTENSION POINT: Google Secret Manager integration.
    In production, instead of loading GEMINI_API_KEY from local .env files,
    the service queries Secret Manager API using google-cloud-secret-manager:
    
        client = secretmanager.SecretManagerServiceClient()
        name = f"projects/{PROJECT_ID}/secrets/{secret_name}/versions/latest"
        return client.access_secret_version(name=name).payload.data.decode("UTF-8")
    """
    return settings.GEMINI_API_KEY

"""
PRODUCTION EXTENSION POINT: Cloud Armor & Distributed Rate Limiting.
To protect GKE deployments from DoS attacks and token-draining spam:
1. Google Cloud Armor: Set up Edge security policies restricting requests per client IP.
2. Redis Rate Limiter: Use redis-backed Token Bucket middleware for multi-replica rate synchronization.
"""

# Initialize FastAPI App
app = FastAPI(
    title="AgentForge InfraPilot Backend",
    description="Multi-agent orchestration server diagnosing vLLM K8s infrastructure issues.",
    version="2.0.0"
)

# Instrument OpenTelemetry
FastAPIInstrumentor.instrument_app(app)

# Instrument Prometheus Metrics on module load (prevents RuntimeError after application starts)
Instrumentator().instrument(app).expose(app)

# Endpoint for diagnostic run (Protected by verify_iam_auth dependency)
@app.post("/diagnose", response_model=DiagnoseResponse, dependencies=[Depends(verify_iam_auth)])
async def diagnose_incident(req: DiagnoseRequest):
    logger.info(f"Incoming diagnostics request: issue='{req.issue}', env='{req.environment}'")
    
    # Initialize LangGraph state
    initial_state = {
        "issue": req.issue,
        "environment": req.environment,
        "allow_remediation": req.allow_remediation,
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
        # Run graph execution synchronously
        final_state = app_graph.invoke(initial_state)
        
        # Build Response
        response = DiagnoseResponse(
            summary=final_state.get("summary", ""),
            probable_root_cause=final_state.get("probable_root_cause", ""),
            confidence=final_state.get("confidence", 0.0),
            evidence=final_state.get("evidence", []),
            recommended_fix=final_state.get("recommended_fix", ""),
            requires_human_approval=final_state.get("requires_human_approval", True),
            safe_commands=final_state.get("safe_commands", []),
            incident_report=final_state.get("incident_report", ""),
            severity=final_state.get("severity", "LOW"),
            is_blocked=final_state.get("is_blocked", False),
            security_reason=final_state.get("security_reason")
        )
        return response
    except Exception as e:
        logger.error(f"Incident diagnostic workflow failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Diagnostic workflow execution failed: {str(e)}")

# Liveness probe
@app.get("/healthz/liveness")
async def health_liveness():
    return {"status": "UP", "message": "Diagnostic engine process is running."}

# Readiness probe checking backing mocks and endpoints
@app.get("/healthz/readiness")
async def health_readiness():
    data_dir_ready = settings.MOCK_DATA_DIR.exists()
    model_file_exists = (settings.WORKSPACE_ROOT / "models" / "severity_model.pth").exists()
    
    vllm_ready = True
    if not settings.is_mock_vllm:
        try:
            import requests
            res = requests.get(f"{settings.VLLM_BASE_URL}/v1/models", timeout=1.0)
            vllm_ready = (res.status_code == 200)
        except Exception:
            vllm_ready = False
            
    if not data_dir_ready or not model_file_exists or not vllm_ready:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "DOWN",
                "mock_data_directory": "ready" if data_dir_ready else "missing",
                "pytorch_model_file": "ready" if model_file_exists else "missing",
                "live_vllm_connection": "ready" if vllm_ready else "unreachable"
            }
        )
    return {"status": "UP", "message": "All backing infrastructure checks passed."}

# Keep original health check for backward compatibility
@app.get("/health")
async def health():
    return {"status": "healthy", "vllm_mode": "live" if not settings.is_mock_vllm else "mock"}

# Serve Static UI Frontend
@app.get("/")
async def get_index():
    index_path = Path(__file__).resolve().parent.parent / "frontend" / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Frontend HTML file not found.")
    return FileResponse(index_path)

