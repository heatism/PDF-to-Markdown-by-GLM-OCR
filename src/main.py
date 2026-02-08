#!/usr/bin/env python3
"""PDF to Markdown Converter - Entry Point."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.gui import PDFToMarkdownApp


def main():
    """Run the PDF to Markdown converter application."""
    app = PDFToMarkdownApp()
    app.run()


if __name__ == "__main__":
    main()
