"""PDF to image conversion using PyMuPDF."""

from pathlib import Path
from typing import Iterator, Tuple

import fitz
from PIL import Image

from src.utils.exceptions import PDFProcessingError


class PDFProcessor:
    """Converts PDF pages to images."""

    def __init__(self, dpi: int = 200):
        """Initialize PDF processor.

        Args:
            dpi: Resolution for image conversion (default: 200)
        """
        self.dpi = dpi
        self._zoom = dpi / 72.0

    def get_page_count(self, pdf_path: Path) -> int:
        """Get the number of pages in a PDF.

        Args:
            pdf_path: Path to PDF file

        Returns:
            Number of pages

        Raises:
            PDFProcessingError: If PDF cannot be opened
        """
        try:
            doc = fitz.open(pdf_path)
            count = len(doc)
            doc.close()
            return count
        except Exception as e:
            raise PDFProcessingError(f"Failed to open PDF: {e}")

    def validate_pdf(self, pdf_path: Path) -> Tuple[bool, str]:
        """Validate a PDF file.

        Args:
            pdf_path: Path to PDF file

        Returns:
            Tuple of (is_valid, message)
        """
        if not pdf_path.exists():
            return False, f"File not found: {pdf_path}"

        if not pdf_path.suffix.lower() == ".pdf":
            return False, "File is not a PDF"

        try:
            doc = fitz.open(pdf_path)
            page_count = len(doc)
            doc.close()
            if page_count == 0:
                return False, "PDF has no pages"
            return True, f"Valid PDF with {page_count} pages"
        except Exception as e:
            return False, f"Invalid PDF: {e}"

    def convert_page_to_image(self, pdf_path: Path, page_num: int) -> Image.Image:
        """Convert a single PDF page to an image.

        Args:
            pdf_path: Path to PDF file
            page_num: Page number (0-indexed)

        Returns:
            PIL Image object

        Raises:
            PDFProcessingError: If conversion fails
        """
        try:
            doc = fitz.open(pdf_path)
            if page_num >= len(doc):
                doc.close()
                raise PDFProcessingError(
                    f"Page {page_num} does not exist (total: {len(doc)} pages)"
                )

            page = doc[page_num]
            mat = fitz.Matrix(self._zoom, self._zoom)
            pix = page.get_pixmap(matrix=mat, alpha=False)

            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)

            doc.close()
            return img
        except PDFProcessingError:
            raise
        except Exception as e:
            raise PDFProcessingError(f"Failed to convert page {page_num}: {e}")

    def iterate_pages(self, pdf_path: Path) -> Iterator[Tuple[int, Image.Image]]:
        """Iterate through all pages of a PDF as images.

        Args:
            pdf_path: Path to PDF file

        Yields:
            Tuple of (page_number, PIL Image)

        Raises:
            PDFProcessingError: If processing fails
        """
        doc = None
        try:
            doc = fitz.open(pdf_path)
            mat = fitz.Matrix(self._zoom, self._zoom)

            for page_num in range(len(doc)):
                page = doc[page_num]
                pix = page.get_pixmap(matrix=mat, alpha=False)
                img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                yield page_num, img
        except PDFProcessingError:
            raise
        except Exception as e:
            raise PDFProcessingError(f"Failed to process PDF: {e}")
        finally:
            if doc:
                doc.close()
