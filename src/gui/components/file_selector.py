"""File selection component."""

from pathlib import Path
from typing import Optional, Callable

import customtkinter as ctk
from tkinter import filedialog


class FileSelector(ctk.CTkFrame):
    """Widget for selecting PDF files."""

    def __init__(
        self,
        master,
        on_file_selected: Optional[Callable[[Path], None]] = None,
        **kwargs
    ):
        """Initialize file selector.

        Args:
            master: Parent widget
            on_file_selected: Callback when file is selected
            **kwargs: Additional frame arguments
        """
        super().__init__(master, **kwargs)
        self._selected_file: Optional[Path] = None
        self._on_file_selected = on_file_selected

        self._setup_ui()

    def _setup_ui(self):
        """Set up the UI components."""
        self.grid_columnconfigure(1, weight=1)

        self._label = ctk.CTkLabel(self, text="PDF File:")
        self._label.grid(row=0, column=0, padx=(10, 5), pady=10, sticky="w")

        self._entry = ctk.CTkEntry(self, placeholder_text="Select a PDF file...")
        self._entry.grid(row=0, column=1, padx=5, pady=10, sticky="ew")
        self._entry.configure(state="disabled")

        self._browse_btn = ctk.CTkButton(
            self, text="Browse", width=80, command=self._browse_file
        )
        self._browse_btn.grid(row=0, column=2, padx=(5, 10), pady=10)

    def _browse_file(self):
        """Open file dialog to select a PDF."""
        file_path = filedialog.askopenfilename(
            title="Select PDF File",
            filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")],
        )

        if file_path:
            self.set_file(Path(file_path))

    def set_file(self, path: Path):
        """Set the selected file.

        Args:
            path: Path to the file
        """
        self._selected_file = path
        self._entry.configure(state="normal")
        self._entry.delete(0, "end")
        self._entry.insert(0, str(path))
        self._entry.configure(state="disabled")

        if self._on_file_selected:
            self._on_file_selected(path)

    def get_file(self) -> Optional[Path]:
        """Get the selected file path.

        Returns:
            Path to selected file or None
        """
        return self._selected_file

    def clear(self):
        """Clear the selection."""
        self._selected_file = None
        self._entry.configure(state="normal")
        self._entry.delete(0, "end")
        self._entry.configure(state="disabled")

    def set_enabled(self, enabled: bool):
        """Enable or disable the selector.

        Args:
            enabled: Whether to enable
        """
        state = "normal" if enabled else "disabled"
        self._browse_btn.configure(state=state)
