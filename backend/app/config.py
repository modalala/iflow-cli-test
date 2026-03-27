# backend/app/config.py
import os
from pathlib import Path
from dataclasses import dataclass


@dataclass
class Config:
    """应用配置"""

    port: int = 8000
    host: str = "0.0.0.0"
    database_url: str = "../data/sessions.db"
    skills_dir: str = "../skills"
    iflow_cli_path: str = "iflow"

    @classmethod
    def from_env(cls) -> "Config":
        return cls(
            port=int(os.getenv("BACKEND_PORT", "8000")),
            host=os.getenv("BACKEND_HOST", "0.0.0.0"),
            database_url=os.getenv(
                "DATABASE_URL", str(Path(__file__).parent.parent.parent / "data" / "sessions.db")
            ),
            skills_dir=os.getenv(
                "SKILLS_DIR", str(Path(__file__).parent.parent.parent / "skills")
            ),
            iflow_cli_path=os.getenv("IFLOW_CLI_PATH", "iflow"),
        )


config = Config.from_env()
