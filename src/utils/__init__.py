"""Utility modules."""

from .config import AppConfig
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
    "PDFConverterError",
    "PDFProcessingError",
    "OCREngineError",
    "OllamaConnectionError",
    "ModelNotFoundError",
    "ConfigurationError",
]
