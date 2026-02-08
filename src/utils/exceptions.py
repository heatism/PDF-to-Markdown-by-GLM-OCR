"""Custom exceptions for PDF to Markdown converter."""


class PDFConverterError(Exception):
    """Base exception for PDF converter."""
    pass


class PDFProcessingError(PDFConverterError):
    """Error during PDF processing."""
    pass


class OCREngineError(PDFConverterError):
    """Error during OCR processing."""
    pass


class OllamaConnectionError(OCREngineError):
    """Error connecting to Ollama server."""
    pass


class ModelNotFoundError(OCREngineError):
    """Specified model not found in Ollama."""
    pass


class ConfigurationError(PDFConverterError):
    """Error in configuration."""
    pass
