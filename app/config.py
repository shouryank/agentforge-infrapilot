import os
from pathlib import Path
from dotenv import load_dotenv

# Load env variables from .env
load_dotenv()

class AppSettings:
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "prod")
    
    # Workspace directories
    WORKSPACE_ROOT: Path = Path(__file__).resolve().parent.parent
    
    # Resolve the data directory, using env or default to workspace path
    _mock_dir_env = os.getenv("MOCK_DATA_DIR")
    if _mock_dir_env:
        MOCK_DATA_DIR: Path = Path(_mock_dir_env)
    else:
        MOCK_DATA_DIR: Path = WORKSPACE_ROOT / "artifacts" / "data"
        
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    VLLM_BASE_URL: str = os.getenv("VLLM_BASE_URL", "")
    VLLM_API_KEY: str = os.getenv("VLLM_API_KEY", "")
    
    @property
    def is_mock_vllm(self) -> bool:
        return not bool(self.VLLM_BASE_URL)

settings = AppSettings()
