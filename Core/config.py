
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import logging

# Configure basic logging for config startup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SovereignConfig")

class SovereignConfig:
    def __init__(self):
        self.ROOT_DRIVE = self._detect_drive()
        self.SYSTEM_ROOT = Path(f"{self.ROOT_DRIVE}/Antigravity/Sovereign")
        
        # Core Paths
        self.CORE_DIR = self.SYSTEM_ROOT / "Core"
        self.JARVIS_CORE = self.CORE_DIR / "jarvis.py"
        self.DESKTOP_DIR = Path(os.path.expanduser("~/Desktop"))
        
        # Memory & Data
        self.MEMORY_DIR = self.SYSTEM_ROOT / "Jarvis" / "Memory"
        self.LOG_FILE = self.MEMORY_DIR / "system.log"
        self.PREFS_FILE = self.MEMORY_DIR / "user_preferences.md"
        self.TASK_KB_FILE = self.MEMORY_DIR / "task_knowledge_base.md"
        
        # Agents
        self.AGENTS_DIR = self.SYSTEM_ROOT / "Jarvis" / "Agents"
        
        # UI & Backend
        self.UI_BACKEND_DIR = self.SYSTEM_ROOT / "Dashboard" / "backend"
        self.ENV_FILE = self.UI_BACKEND_DIR / ".env"
        
        self._setup_env()
        self._ensure_dirs()
        
        logger.info(f"Sovereign Config Loaded. Root: {self.SYSTEM_ROOT}")

    def _detect_drive(self) -> str:
        """Detects if Antigravity is on D: (preferred) or C:"""
        if os.path.exists("D:/Antigravity"):
            return "D:"
        return "C:"

    def _setup_env(self):
        """Loads environment variables from central .env"""
        if self.ENV_FILE.exists():
            load_dotenv(self.ENV_FILE)
        else:
            logger.warning(f"Environment file not found at {self.ENV_FILE}")

    def _ensure_dirs(self):
        """Creates necessary directories if they don't exist"""
        try:
            self.MEMORY_DIR.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            logger.error(f"Failed to create memory directory: {e}")

# Global Instance
config = SovereignConfig()
