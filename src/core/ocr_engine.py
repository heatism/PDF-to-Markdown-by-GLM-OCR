"""OCR engine using Ollama GLM-OCR model."""

import io
import math
import base64
from typing import Optional, List, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed

from PIL import Image
import ollama
from ollama import Client

from src.utils.exceptions import OCREngineError, OllamaConnectionError, ModelNotFoundError


class OCREngine:
    """OCR processing using Ollama GLM-OCR model."""

    DEFAULT_PROMPT = (
        "Extract all text from this image as Markdown. "
        "Preserve headings, lists, tables, code blocks, and emphasis. "
        "Output only the Markdown content."
    )

    def __init__(
        self,
        host: str = "http://localhost:11434",
        model: str = "glm-ocr",
        max_image_pixels: int = 4_000_000,
        image_format: str = "PNG",
        jpeg_quality: int = 95,
        resize_algorithm: str = "LANCZOS",
    ):
        """Initialize OCR engine.

        Args:
            host: Ollama server URL
            model: Model name to use
            max_image_pixels: Maximum number of pixels before resizing
            image_format: Image format for encoding ("PNG" or "JPEG")
            jpeg_quality: JPEG quality (1-100), only used when image_format is "JPEG"
            resize_algorithm: PIL resize algorithm name ("LANCZOS" or "BILINEAR")
        """
        self.host = host
        self.model = model
        self.max_image_pixels = max_image_pixels
        self.image_format = image_format.upper()
        self.jpeg_quality = jpeg_quality
        self.resize_algorithm = getattr(Image, resize_algorithm.upper(), Image.LANCZOS)
        self._client: Optional[Client] = None

    @property
    def client(self) -> Client:
        """Get or create Ollama client."""
        if self._client is None:
            self._client = Client(host=self.host)
        return self._client

    def check_connection(self) -> bool:
        """Check if Ollama server is reachable.

        Returns:
            True if connection successful

        Raises:
            OllamaConnectionError: If connection fails
        """
        try:
            self.client.list()
            return True
        except Exception as e:
            raise OllamaConnectionError(f"Cannot connect to Ollama at {self.host}: {e}")

    def check_model_available(self) -> bool:
        """Check if the specified model is available.

        Returns:
            True if model is available

        Raises:
            ModelNotFoundError: If model is not found
        """
        try:
            models = self.client.list()
            model_names = [m.model for m in models.models]

            if self.model in model_names or f"{self.model}:latest" in model_names:
                return True

            for name in model_names:
                if name.startswith(self.model):
                    return True

            raise ModelNotFoundError(
                f"Model '{self.model}' not found. "
                f"Available models: {', '.join(model_names)}. "
                f"Run 'ollama pull {self.model}' to download it."
            )
        except ModelNotFoundError:
            raise
        except Exception as e:
            raise OCREngineError(f"Failed to check model availability: {e}")

    def _resize_if_needed(self, image: Image.Image) -> Image.Image:
        """Resize image if it exceeds the max pixel limit.

        Args:
            image: PIL Image object

        Returns:
            Original or resized PIL Image
        """
        w, h = image.size
        total_pixels = w * h
        if total_pixels <= self.max_image_pixels:
            return image
        scale = math.sqrt(self.max_image_pixels / total_pixels)
        new_w = int(w * scale)
        new_h = int(h * scale)
        return image.resize((new_w, new_h), self.resize_algorithm)

    def _image_to_base64(self, image: Image.Image) -> str:
        """Convert PIL Image to base64 string.

        Args:
            image: PIL Image object

        Returns:
            Base64 encoded string
        """
        image = self._resize_if_needed(image)
        buffer = io.BytesIO()
        if self.image_format == "JPEG":
            if image.mode in ("RGBA", "LA", "P"):
                image = image.convert("RGB")
            image.save(buffer, format="JPEG", quality=self.jpeg_quality)
        else:
            image.save(buffer, format="PNG")
        buffer.seek(0)
        return base64.b64encode(buffer.read()).decode("utf-8")

    def process_image(self, image: Image.Image, prompt: Optional[str] = None) -> str:
        """Process an image and extract text as Markdown.

        Args:
            image: PIL Image object
            prompt: Custom prompt (optional)

        Returns:
            Extracted text in Markdown format

        Raises:
            OCREngineError: If processing fails
        """
        if prompt is None:
            prompt = self.DEFAULT_PROMPT

        try:
            img_base64 = self._image_to_base64(image)

            response = self.client.chat(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                        "images": [img_base64],
                    }
                ],
                keep_alive=-1,
            )

            return response.message.content
        except Exception as e:
            raise OCREngineError(f"OCR processing failed: {e}")

    def process_pages_parallel(
        self,
        pages: List[Tuple[int, Image.Image]],
        prompt: Optional[str] = None,
        max_workers: int = 2,
    ) -> List[Tuple[int, str]]:
        """Process multiple pages in parallel using ThreadPoolExecutor.

        Args:
            pages: List of (page_number, PIL Image) tuples
            prompt: Custom prompt (optional)
            max_workers: Maximum number of concurrent OCR workers

        Returns:
            List of (page_number, markdown_content) tuples
        """
        results: List[Tuple[int, str]] = []

        def _process_one(page_num: int, image: Image.Image) -> Tuple[int, str]:
            content = self.process_image(image, prompt)
            return page_num, content

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(_process_one, pn, img): pn
                for pn, img in pages
            }
            for future in as_completed(futures):
                page_num = futures[future]
                try:
                    results.append(future.result())
                except Exception as e:
                    results.append((page_num, f"<!-- OCR Error: {e} -->"))

        return results

    def unload_model(self) -> None:
        """Unload the model from Ollama to free memory."""
        try:
            self.client.generate(
                model=self.model,
                prompt="",
                keep_alive=0,
            )
        except Exception:
            pass
