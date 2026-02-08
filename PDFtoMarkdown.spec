# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec file for PDF to Markdown Converter."""

import os
import sys
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Paths
PROJECT_ROOT = os.path.abspath(".")
ICON_PATH = os.path.join(PROJECT_ROOT, "assets", "AppIcon.icns")

# ---- Data files ----
# customtkinter: theme JSON, fonts, icons (ThemeManager resolves via __file__)
datas = collect_data_files("customtkinter")

# tkinterdnd2: tkdnd shared libraries and Tcl scripts
datas += collect_data_files("tkinterdnd2")

# Application source code
datas += [(os.path.join(PROJECT_ROOT, "src"), "src")]

# ---- Hidden imports ----
# Dynamic imports not detected by static analysis
hiddenimports = [
    # Application modules
    "src",
    "src.main",
    "src.core",
    "src.core.pdf_processor",
    "src.core.ocr_engine",
    "src.core.markdown_builder",
    "src.gui",
    "src.gui.app",
    "src.gui.components",
    "src.gui.components.file_selector",
    "src.gui.components.file_list",
    "src.gui.components.progress_panel",
    "src.gui.components.settings_panel",
    "src.utils",
    "src.utils.config",
    "src.utils.exceptions",
    # ollama and its dependencies (uses httpx internally)
    "ollama",
    "httpx",
    "httpx._transports",
    "httpx._transports.default",
    "anyio",
    "anyio._backends",
    "anyio._backends._asyncio",
    "pydantic",
    "pydantic.deprecated",
    "pydantic.deprecated.decorator",
    # tkinter DnD
    "tkinterdnd2",
    "tkinterdnd2.TkinterDnD",
    # PyMuPDF
    "fitz",
    "pymupdf",
    # Image processing
    "PIL",
    "PIL.Image",
    "PIL.ImageDraw",
    "PIL.ImageFont",
    # Standard library modules sometimes missed
    "queue",
    "json",
    "base64",
    "io",
    "math",
    "dataclasses",
    "concurrent.futures",
    "threading",
]

# Collect all ollama submodules
hiddenimports += collect_submodules("ollama")
hiddenimports += collect_submodules("pydantic")

# ---- Binaries ----
binaries = []

# PyMuPDF native libraries (dlopen-loaded, may not be auto-detected)
try:
    import pymupdf
    pymupdf_dir = Path(pymupdf.__file__).parent
    dylibs = list(pymupdf_dir.glob("*.dylib"))
    sos = list(pymupdf_dir.glob("*.so"))
    for lib in dylibs + sos:
        binaries.append((str(lib), "."))
    if not dylibs and not sos:
        print("WARNING: No PyMuPDF native libraries found in", pymupdf_dir)
except ImportError:
    print("ERROR: pymupdf is not installed. Install it with: pip3 install pymupdf")
    sys.exit(1)

# ---- Analysis ----
a = Analysis(
    [os.path.join(PROJECT_ROOT, "src", "main.py")],
    pathex=[PROJECT_ROOT],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[os.path.join(PROJECT_ROOT, "scripts", "runtime_hook.py")],
    excludes=[
        "matplotlib",
        "numpy",
        "scipy",
        "pandas",
        "IPython",
        "notebook",
        "pytest",
    ],
    noarchive=False,
    optimize=0,
    cipher=block_cipher,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PDFtoMarkdown",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # Disable UPX to avoid code signing issues
    console=False,  # No terminal window
    target_arch=None,  # Build for current architecture
    icon=ICON_PATH if os.path.exists(ICON_PATH) else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="PDF to Markdown",
)

app = BUNDLE(
    coll,
    name="PDF to Markdown.app",
    icon=ICON_PATH if os.path.exists(ICON_PATH) else None,
    bundle_identifier="com.pdftomarkdown.converter",
    info_plist={
        "CFBundleName": "PDF to Markdown",
        "CFBundleDisplayName": "PDF to Markdown Converter",
        "CFBundleShortVersionString": "1.0.0",
        "CFBundleVersion": "1.0.0",
        "CFBundleIdentifier": "com.pdftomarkdown.converter",
        "CFBundlePackageType": "APPL",
        "CFBundleSignature": "????",
        "LSMinimumSystemVersion": "11.0",
        "LSApplicationCategoryType": "public.app-category.productivity",
        "NSHighResolutionCapable": True,
        "NSRequiresAquaSystemAppearance": False,  # Support dark mode
        "CFBundleDocumentTypes": [
            {
                "CFBundleTypeName": "PDF Document",
                "CFBundleTypeRole": "Viewer",
                "LSItemContentTypes": ["com.adobe.pdf"],
                "LSHandlerRank": "Alternate",
            }
        ],
    },
)
