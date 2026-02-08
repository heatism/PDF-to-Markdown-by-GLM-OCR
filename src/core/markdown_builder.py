"""Markdown document builder."""

from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass


@dataclass
class PageContent:
    """Content extracted from a single page."""
    page_number: int
    content: str
    success: bool = True
    error_message: Optional[str] = None


class MarkdownBuilder:
    """Builds a Markdown document from multiple pages."""

    def __init__(self, add_page_breaks: bool = True, add_page_numbers: bool = True):
        """Initialize Markdown builder.

        Args:
            add_page_breaks: Add horizontal rules between pages
            add_page_numbers: Add page number comments
        """
        self.add_page_breaks = add_page_breaks
        self.add_page_numbers = add_page_numbers
        self._pages: List[PageContent] = []

    def add_page(self, page_number: int, content: str) -> None:
        """Add a page's content.

        Args:
            page_number: Page number (0-indexed)
            content: Markdown content
        """
        self._pages.append(PageContent(page_number=page_number, content=content))

    def add_error_page(self, page_number: int, error_message: str) -> None:
        """Add an error placeholder for a failed page.

        Args:
            page_number: Page number (0-indexed)
            error_message: Error description
        """
        self._pages.append(
            PageContent(
                page_number=page_number,
                content=f"<!-- Error processing page {page_number + 1}: {error_message} -->",
                success=False,
                error_message=error_message,
            )
        )

    def build(self) -> str:
        """Build the final Markdown document.

        Returns:
            Complete Markdown content
        """
        if not self._pages:
            return ""

        self._pages.sort(key=lambda p: p.page_number)

        parts: List[str] = []
        for i, page in enumerate(self._pages):
            if self.add_page_numbers:
                parts.append(f"<!-- Page {page.page_number + 1} -->")

            parts.append(page.content.strip())

            if self.add_page_breaks and i < len(self._pages) - 1:
                parts.append("\n---\n")

        return "\n\n".join(parts)

    def save(self, output_path: Path) -> None:
        """Save the Markdown document to a file.

        Args:
            output_path: Path to save the file
        """
        content = self.build()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)

    def get_statistics(self) -> dict:
        """Get statistics about the built document.

        Returns:
            Dictionary with statistics
        """
        successful = sum(1 for p in self._pages if p.success)
        failed = sum(1 for p in self._pages if not p.success)
        total_chars = sum(len(p.content) for p in self._pages if p.success)

        return {
            "total_pages": len(self._pages),
            "successful_pages": successful,
            "failed_pages": failed,
            "total_characters": total_chars,
        }

    def clear(self) -> None:
        """Clear all pages."""
        self._pages = []
