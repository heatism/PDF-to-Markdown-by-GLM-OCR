"""Progress display component."""

from typing import Optional

import customtkinter as ctk


class ProgressPanel(ctk.CTkFrame):
    """Widget for displaying conversion progress."""

    def __init__(self, master, **kwargs):
        """Initialize progress panel.

        Args:
            master: Parent widget
            **kwargs: Additional frame arguments
        """
        super().__init__(master, **kwargs)
        self._total_pages = 0
        self._current_page = 0
        self._total_files = 0
        self._current_file = 0
        self._current_file_name = ""

        self._setup_ui()

    def _setup_ui(self):
        """Set up the UI components."""
        self.grid_columnconfigure(0, weight=1)

        self._status_label = ctk.CTkLabel(
            self, text="Ready", font=ctk.CTkFont(size=14)
        )
        self._status_label.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")

        self._file_label = ctk.CTkLabel(self, text="")
        self._file_label.grid(row=1, column=0, padx=10, pady=2, sticky="w")

        self._progress_bar = ctk.CTkProgressBar(self)
        self._progress_bar.grid(row=2, column=0, padx=10, pady=5, sticky="ew")
        self._progress_bar.set(0)

        self._page_label = ctk.CTkLabel(self, text="")
        self._page_label.grid(row=3, column=0, padx=10, pady=(5, 10), sticky="w")

    def set_total_files(self, total: int):
        """Set the total number of files.

        Args:
            total: Total file count
        """
        self._total_files = total
        self._current_file = 0
        self._update_file_display()

    def set_current_file(self, file_num: int, file_name: str = ""):
        """Set the current file being processed.

        Args:
            file_num: Current file number (0-indexed)
            file_name: Name of the current file
        """
        self._current_file = file_num + 1
        self._current_file_name = file_name
        self._update_file_display()

    def set_total_pages(self, total: int):
        """Set the total number of pages.

        Args:
            total: Total page count
        """
        self._total_pages = total
        self._current_page = 0
        self._update_display()

    def set_current_page(self, page: int):
        """Set the current page being processed.

        Args:
            page: Current page number (0-indexed)
        """
        self._current_page = page + 1
        self._update_display()

    def set_status(self, status: str):
        """Set the status message.

        Args:
            status: Status text
        """
        self._status_label.configure(text=status)

    def set_progress(self, value: float):
        """Set the progress bar value directly.

        Args:
            value: Progress value (0.0 to 1.0)
        """
        self._progress_bar.set(max(0.0, min(1.0, value)))

    def _update_display(self):
        """Update the progress display."""
        if self._total_pages > 0:
            progress = self._current_page / self._total_pages
            self._progress_bar.set(progress)
            self._page_label.configure(
                text=f"Page {self._current_page} of {self._total_pages}"
            )
        else:
            self._progress_bar.set(0)
            self._page_label.configure(text="")

    def _update_file_display(self):
        """Update the file progress display."""
        if self._total_files > 1:
            text = f"File {self._current_file}/{self._total_files}"
            if self._current_file_name:
                text += f": {self._current_file_name}"
            self._file_label.configure(text=text)
        elif self._total_files == 1 and self._current_file_name:
            self._file_label.configure(text=self._current_file_name)
        else:
            self._file_label.configure(text="")

    def reset(self):
        """Reset the progress panel."""
        self._total_pages = 0
        self._current_page = 0
        self._total_files = 0
        self._current_file = 0
        self._current_file_name = ""
        self._progress_bar.set(0)
        self._status_label.configure(text="Ready")
        self._file_label.configure(text="")
        self._page_label.configure(text="")

    def show_complete(self, message: Optional[str] = None):
        """Show completion state.

        Args:
            message: Optional completion message
        """
        self._progress_bar.set(1.0)
        self._status_label.configure(text=message or "Conversion complete!")

    def show_error(self, message: str):
        """Show error state.

        Args:
            message: Error message
        """
        self._status_label.configure(text=f"Error: {message}")
