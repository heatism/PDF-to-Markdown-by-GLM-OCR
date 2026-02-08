"""File list component for multiple PDF files."""

from pathlib import Path
from typing import List, Callable, Optional

import customtkinter as ctk
from tkinter import filedialog

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    HAS_DND = True
except ImportError:
    HAS_DND = False


class FileListItem(ctk.CTkFrame):
    """Single file item in the list."""

    def __init__(
        self,
        master,
        file_path: Path,
        page_count: int,
        on_remove: Callable[[Path], None],
        **kwargs
    ):
        """Initialize file list item.

        Args:
            master: Parent widget
            file_path: Path to the PDF file
            page_count: Number of pages in the PDF
            on_remove: Callback when remove button is clicked
        """
        super().__init__(master, **kwargs)
        self._file_path = file_path
        self._on_remove = on_remove

        self.grid_columnconfigure(1, weight=1)

        icon_label = ctk.CTkLabel(self, text="\U0001F4C4", width=30)
        icon_label.grid(row=0, column=0, padx=(5, 0), pady=5)

        name_label = ctk.CTkLabel(
            self,
            text=f"{file_path.name} ({page_count} pages)",
            anchor="w"
        )
        name_label.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        remove_btn = ctk.CTkButton(
            self,
            text="×",
            width=30,
            height=24,
            command=self._handle_remove
        )
        remove_btn.grid(row=0, column=2, padx=5, pady=5)

    def _handle_remove(self):
        """Handle remove button click."""
        self._on_remove(self._file_path)

    @property
    def file_path(self) -> Path:
        """Get the file path."""
        return self._file_path


class FileListPanel(ctk.CTkFrame):
    """Widget for managing multiple PDF files."""

    def __init__(
        self,
        master,
        on_files_changed: Optional[Callable[[List[Path]], None]] = None,
        get_page_count: Optional[Callable[[Path], int]] = None,
        **kwargs
    ):
        """Initialize file list panel.

        Args:
            master: Parent widget
            on_files_changed: Callback when file list changes
            get_page_count: Function to get page count for a PDF
            **kwargs: Additional frame arguments
        """
        super().__init__(master, **kwargs)
        self._files: List[Path] = []
        self._file_items: dict[Path, FileListItem] = {}
        self._on_files_changed = on_files_changed
        self._get_page_count = get_page_count or (lambda p: 0)
        self._enabled = True

        self._setup_ui()
        self._setup_dnd()

    def _setup_ui(self):
        """Set up the UI components."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="ew")
        header_frame.grid_columnconfigure(0, weight=1)

        label = ctk.CTkLabel(header_frame, text="PDF Files:", anchor="w")
        label.grid(row=0, column=0, sticky="w")

        btn_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        btn_frame.grid(row=0, column=1, sticky="e")

        self._add_btn = ctk.CTkButton(
            btn_frame,
            text="Add",
            width=60,
            command=self._browse_files
        )
        self._add_btn.pack(side="left", padx=2)

        self._clear_btn = ctk.CTkButton(
            btn_frame,
            text="Clear",
            width=60,
            command=self.clear
        )
        self._clear_btn.pack(side="left", padx=2)

        self._list_frame = ctk.CTkScrollableFrame(self, height=150)
        self._list_frame.grid(row=1, column=0, padx=10, pady=(5, 10), sticky="nsew")
        self._list_frame.grid_columnconfigure(0, weight=1)

        self._placeholder_label = ctk.CTkLabel(
            self._list_frame,
            text="Drop PDF files here or click 'Add' to select",
            text_color="gray"
        )
        self._placeholder_label.grid(row=0, column=0, pady=30)

    def _setup_dnd(self):
        """Set up drag and drop support."""
        if not HAS_DND:
            return

        try:
            root = self.winfo_toplevel()
            if hasattr(root, 'drop_target_register'):
                root.drop_target_register(DND_FILES)
                root.dnd_bind('<<Drop>>', self._on_drop)
        except Exception:
            pass

    def _on_drop(self, event):
        """Handle file drop event."""
        if not self._enabled:
            return

        files_str = event.data
        if files_str.startswith('{') and files_str.endswith('}'):
            files = [files_str[1:-1]]
        else:
            import shlex
            try:
                files = shlex.split(files_str)
            except ValueError:
                files = files_str.split()

        for file_path in files:
            path = Path(file_path)
            if path.suffix.lower() == '.pdf' and path.exists():
                self.add_file(path)

    def _browse_files(self):
        """Open file dialog to select PDFs."""
        file_paths = filedialog.askopenfilenames(
            title="Select PDF Files",
            filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")],
        )

        for file_path in file_paths:
            self.add_file(Path(file_path))

    def add_file(self, path: Path) -> bool:
        """Add a file to the list.

        Args:
            path: Path to the PDF file

        Returns:
            True if file was added, False if already in list
        """
        if path in self._files:
            return False

        try:
            page_count = self._get_page_count(path)
        except Exception:
            page_count = 0

        self._files.append(path)

        if len(self._files) == 1:
            self._placeholder_label.grid_forget()

        item = FileListItem(
            self._list_frame,
            path,
            page_count,
            on_remove=self.remove_file
        )
        item.grid(row=len(self._files), column=0, padx=5, pady=2, sticky="ew")
        self._file_items[path] = item

        self._notify_change()
        return True

    def remove_file(self, path: Path):
        """Remove a file from the list.

        Args:
            path: Path to remove
        """
        if path not in self._files:
            return

        self._files.remove(path)

        if path in self._file_items:
            self._file_items[path].destroy()
            del self._file_items[path]

        self._reindex_items()

        if len(self._files) == 0:
            self._placeholder_label.grid(row=0, column=0, pady=30)

        self._notify_change()

    def _reindex_items(self):
        """Reindex items after removal."""
        for i, path in enumerate(self._files):
            if path in self._file_items:
                self._file_items[path].grid(row=i + 1, column=0, padx=5, pady=2, sticky="ew")

    def clear(self):
        """Clear all files."""
        for item in self._file_items.values():
            item.destroy()
        self._file_items.clear()
        self._files.clear()

        self._placeholder_label.grid(row=0, column=0, pady=30)
        self._notify_change()

    def get_files(self) -> List[Path]:
        """Get the list of files.

        Returns:
            List of file paths
        """
        return self._files.copy()

    def set_enabled(self, enabled: bool):
        """Enable or disable the panel.

        Args:
            enabled: Whether to enable
        """
        self._enabled = enabled
        state = "normal" if enabled else "disabled"
        self._add_btn.configure(state=state)
        self._clear_btn.configure(state=state)

    def _notify_change(self):
        """Notify that file list changed."""
        if self._on_files_changed:
            self._on_files_changed(self._files.copy())
