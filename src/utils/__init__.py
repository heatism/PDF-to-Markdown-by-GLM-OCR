"""Utility modules."""

from .config import AppConfig, ProcessingMode, ModeParams, MODE_PRESETS
from .exceptions import (
    PDFConverterError,
    PDFProcessingError,
    OCREngineError,
    OllamaConnectionError,
    ModelNotFoundError,
    ConfigurationError,
)

__all__ = [
    "AppConfig",
    "ProcessingMode",
    "ModeParams",
    "MODE_PRESETS",
    "PDFConverterError",
    "PDFProcessingError",
    "OCREngineError",
    "OllamaConnectionError",
    "ModelNotFoundError",
    "ConfigurationError",
]
