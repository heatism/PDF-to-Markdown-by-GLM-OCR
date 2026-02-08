"""Configuration management for PDF to Markdown converter."""

import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class AppConfig:
    """Application configuration."""
    ollama_host: str = "http://localhost:11434"
    model_name: str = "glm-ocr"
    dpi: int = 200
    output_dir: str = ""
    theme: str = "dark"

    @classmethod
    def load(cls, config_path: Optional[Path] = None) -> "AppConfig":
        """Load configuration from file."""
        if config_path is None:
            config_path = cls._get_default_config_path()

        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return cls(**data)
        return cls()

    def save(self, config_path: Optional[Path] = None) -> None:
        """Save configuration to file."""
        if config_path is None:
            config_path = self._get_default_config_path()

        config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(asdict(self), f, indent=2, ensure_ascii=False)

    @staticmethod
    def _get_default_config_path() -> Path:
        """Get default configuration file path."""
        return Path.home() / ".pdf_to_markdown" / "config.json"
