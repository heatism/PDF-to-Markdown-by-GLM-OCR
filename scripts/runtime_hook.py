"""PyInstaller runtime hook for PDF to Markdown Converter.

Ensures sys.path includes the bundled directory so that
``from src.xxx import ...`` works correctly inside a frozen .app.
"""

import sys

if getattr(sys, "frozen", False):
    # Running inside a PyInstaller bundle
    bundle_dir = sys._MEIPASS  # noqa: SLF001
    if bundle_dir not in sys.path:
        sys.path.insert(0, bundle_dir)
