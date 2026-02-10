"""Configuration management for PDF to Markdown converter."""

import json
from enum import Enum
from pathlib import Path
from dataclasses import dataclass, asdict, fields
from typing import Optional


class ProcessingMode(str, Enum):
    """Processing mode for PDF conversion."""
    SPEED = "speed"
    QUALITY = "quality"


@dataclass
class ModeParams:
    """Parameters for a processing mode."""
    dpi: int
    max_image_pixels: int
    max_workers: int
    image_format: str
    jpeg_quality: int
    resize_algorithm: str
    queue_size: int


MODE_PRESETS: dict[ProcessingMode, ModeParams] = {
    ProcessingMode.SPEED: ModeParams(
        dpi=120,
        max_image_pixels=2_000_000,
        max_workers=3,
        image_format="JPEG",
        jpeg_quality=85,
        resize_algorithm="BILINEAR",
        queue_size=5,
    ),
    ProcessingMode.QUALITY: ModeParams(
        dpi=300,
        max_image_pixels=6_000_000,
        max_workers=2,
        image_format="PNG",
        jpeg_quality=95,
        resize_algorithm="LANCZOS",
        queue_size=3,
    ),
}


@dataclass
class AppConfig:
    """Application configuration."""
    ollama_host: str = "http://localhost:11434"
    model_name: str = "glm-ocr"
    dpi: int = 200
    output_dir: str = ""
    theme: str = "dark"
    processing_mode: str = "quality"

    @classmethod
    def load(cls, config_path: Optional[Path] = None) -> "AppConfig":
        """Load configuration from file."""
        if config_path is None:
            config_path = cls._get_default_config_path()

        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                valid_fields = {f.name for f in fields(cls)}
                filtered = {k: v for k, v in data.items() if k in valid_fields}
                return cls(**filtered)
        return cls()

    def save(self, config_path: Optional[Path] = None) -> None:
        """Save configuration to file."""
        if config_path is None:
            config_path = self._get_default_config_path()

        config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(asdict(self), f, indent=2, ensure_ascii=False)

    def get_mode_params(self) -> ModeParams:
        """Get parameters for the current processing mode.

        Returns ModeParams with the user's DPI setting overriding the preset DPI.
        Falls back to QUALITY mode for invalid processing_mode values.
        """
        try:
            mode = ProcessingMode(self.processing_mode)
        except ValueError:
            mode = ProcessingMode.QUALITY

        params = MODE_PRESETS[mode]
        return ModeParams(
            dpi=self.dpi,
            max_image_pixels=params.max_image_pixels,
            max_workers=params.max_workers,
            image_format=params.image_format,
            jpeg_quality=params.jpeg_quality,
            resize_algorithm=params.resize_algorithm,
            queue_size=params.queue_size,
        )

    @staticmethod
    def _get_default_config_path() -> Path:
        """Get default configuration file path."""
        return Path.home() / ".pdf_to_markdown" / "config.json"
