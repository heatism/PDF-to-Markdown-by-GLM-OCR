"""Main application window."""

import queue
import threading
from pathlib import Path
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor, Future
from tkinter import filedialog, messagebox

import customtkinter as ctk

try:
    from tkinterdnd2 import TkinterDnD
    HAS_DND = True
except ImportError:
    HAS_DND = False

from src.core import PDFProcessor, OCREngine, MarkdownBuilder
from src.utils import AppConfig, OllamaConnectionError, ModelNotFoundError
from src.gui.components import FileListPanel, ProgressPanel, SettingsPanel

_SENTINEL = None  # Signals end of page production


class PDFToMarkdownApp(TkinterDnD.Tk if HAS_DND else ctk.CTk):
    """Main application window."""

    def __init__(self):
        """Initialize the application."""
        super().__init__()

        self._config = AppConfig.load()
        self._apply_theme()

        self.title("PDF to Markdown Converter")
        self.geometry("800x600")
        self.minsize(600, 400)

        # Apply dark background for TkinterDnD.Tk base class
        if HAS_DND:
            self._apply_dark_window()

        self._pdf_files: List[Path] = []
        self._is_converting = False
        self._conversion_thread: Optional[threading.Thread] = None

        self._setup_ui()

    def _apply_theme(self):
        """Apply the configured theme."""
        ctk.set_appearance_mode(self._config.theme)
        ctk.set_default_color_theme("blue")

    def _apply_dark_window(self):
        """Apply dark theme to the main window when using TkinterDnD."""
        if self._config.theme.lower() in ("dark", "system"):
            self.configure(bg="#1a1a1a")
        else:
            self.configure(bg="#ebebeb")

    def _setup_ui(self):
        """Set up the UI components."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        self._create_menu()

        self._file_list = FileListPanel(
            self,
            on_files_changed=self._on_files_changed,
            get_page_count=self._get_page_count
        )
        self._file_list.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        self.grid_rowconfigure(1, weight=0, minsize=200)

        self._info_frame = ctk.CTkFrame(self)
        self._info_frame.grid(row=2, column=0, padx=10, pady=5, sticky="ew")
        self._info_frame.grid_columnconfigure(0, weight=1)

        self._info_label = ctk.CTkLabel(
            self._info_frame, text="Add PDF files to begin"
        )
        self._info_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        self._progress_panel = ProgressPanel(self)
        self._progress_panel.grid(row=3, column=0, padx=10, pady=5, sticky="ew")

        self._preview_frame = ctk.CTkFrame(self)
        self._preview_frame.grid(row=4, column=0, padx=10, pady=5, sticky="nsew")
        self._preview_frame.grid_columnconfigure(0, weight=1)
        self._preview_frame.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        self._preview_text = ctk.CTkTextbox(self._preview_frame, wrap="word")
        self._preview_text.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        self._button_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._button_frame.grid(row=5, column=0, padx=10, pady=10, sticky="e")

        self._convert_btn = ctk.CTkButton(
            self._button_frame,
            text="Convert All",
            width=120,
            command=self._start_conversion,
            state="disabled",
        )
        self._convert_btn.pack(side="left", padx=5)

    def _create_menu(self):
        """Create the menu bar."""
        self._menu_frame = ctk.CTkFrame(self, height=40, fg_color="transparent")
        self._menu_frame.grid(row=0, column=0, sticky="new")

        menu_btn_frame = ctk.CTkFrame(self._menu_frame, fg_color="transparent")
        menu_btn_frame.pack(side="right", padx=10, pady=5)

        self._settings_btn = ctk.CTkButton(
            menu_btn_frame, text="Settings", width=80, command=self._open_settings
        )
        self._settings_btn.pack(side="right")

    def _get_page_count(self, path: Path) -> int:
        """Get page count for a PDF file.

        Args:
            path: Path to PDF file

        Returns:
            Number of pages
        """
        try:
            processor = PDFProcessor(dpi=self._config.dpi)
            return processor.get_page_count(path)
        except Exception:
            return 0

    def _on_files_changed(self, files: List[Path]):
        """Handle file list changes.

        Args:
            files: Updated list of files
        """
        self._pdf_files = files

        if len(files) == 0:
            self._info_label.configure(text="Add PDF files to begin")
            self._convert_btn.configure(state="disabled")
        else:
            total_pages = sum(self._get_page_count(f) for f in files)
            self._info_label.configure(
                text=f"{len(files)} file(s) selected ({total_pages} total pages)"
            )
            self._convert_btn.configure(state="normal")

    def _open_settings(self):
        """Open the settings dialog."""
        SettingsPanel(self, self._config, on_save=self._on_settings_saved)

    def _on_settings_saved(self, config: AppConfig):
        """Handle settings save.

        Args:
            config: Updated configuration
        """
        self._config = config
        self._apply_theme()

    def _start_conversion(self):
        """Start the PDF conversion process."""
        if len(self._pdf_files) == 0 or self._is_converting:
            return

        self._is_converting = True
        self._convert_btn.configure(state="disabled")
        self._file_list.set_enabled(False)
        self._preview_text.delete("1.0", "end")

        self._conversion_thread = threading.Thread(
            target=self._run_conversion, daemon=True
        )
        self._conversion_thread.start()

    def _run_conversion(self):
        """Run the conversion in a background thread using producer-consumer pipeline."""
        try:
            self.after(0, lambda: self._progress_panel.set_status("Connecting to Ollama..."))

            mode_params = self._config.get_mode_params()

            ocr = OCREngine(
                host=self._config.ollama_host,
                model=self._config.model_name,
                max_image_pixels=mode_params.max_image_pixels,
                image_format=mode_params.image_format,
                jpeg_quality=mode_params.jpeg_quality,
                resize_algorithm=mode_params.resize_algorithm,
            )
            ocr.check_connection()
            ocr.check_model_available()

            processor = PDFProcessor(dpi=mode_params.dpi)

            total_files = len(self._pdf_files)
            self.after(0, lambda: self._progress_panel.set_total_files(total_files))

            successful_files = 0
            failed_files = 0

            for file_idx, pdf_path in enumerate(self._pdf_files):
                self.after(
                    0,
                    lambda idx=file_idx, name=pdf_path.name: self._progress_panel.set_current_file(idx, name)
                )

                try:
                    builder = MarkdownBuilder()
                    page_count = processor.get_page_count(pdf_path)
                    self.after(0, lambda pc=page_count: self._progress_panel.set_total_pages(pc))

                    self.after(
                        0,
                        lambda name=pdf_path.name: self._append_preview(
                            f"\n\n{'='*50}\n# {name}\n{'='*50}\n"
                        )
                    )

                    # Producer-Consumer pipeline with parallel OCR
                    page_queue: queue.Queue = queue.Queue(maxsize=mode_params.queue_size)
                    progress_lock = threading.Lock()
                    completed_pages = [0]

                    def producer():
                        """Convert PDF pages to images and push to queue."""
                        try:
                            for page_num, image in processor.iterate_pages(pdf_path):
                                page_queue.put((page_num, image))
                        finally:
                            page_queue.put(_SENTINEL)

                    producer_thread = threading.Thread(target=producer, daemon=True)
                    producer_thread.start()

                    # Consumer: pull from queue and submit to ThreadPoolExecutor
                    with ThreadPoolExecutor(max_workers=mode_params.max_workers) as executor:
                        pending_futures: List[Future] = []

                        while True:
                            item = page_queue.get()
                            if item is _SENTINEL:
                                break

                            page_num, image = item

                            def ocr_task(pn=page_num, img=image):
                                try:
                                    content = ocr.process_image(img)
                                    return pn, content, None
                                except Exception as e:
                                    return pn, None, str(e)

                            pending_futures.append(executor.submit(ocr_task))

                        # Wait for all OCR futures to complete
                        for future in pending_futures:
                            pn, content, error = future.result()

                            with progress_lock:
                                completed_pages[0] += 1
                                done = completed_pages[0]

                            self.after(
                                0,
                                lambda p=pn, d=done: (
                                    self._progress_panel.set_status(f"Processing page {p + 1}..."),
                                    self._progress_panel.set_current_page(d - 1),
                                ),
                            )

                            if error is None:
                                builder.add_page(pn, content)
                                self.after(
                                    0,
                                    lambda c=content, p=pn: self._append_preview(
                                        f"\n\n<!-- Page {p + 1} -->\n{c}"
                                    ),
                                )
                            else:
                                builder.add_error_page(pn, error)
                                self.after(
                                    0,
                                    lambda p=pn, err=error: self._append_preview(
                                        f"\n\n<!-- Page {p + 1}: Error - {err} -->\n"
                                    ),
                                )

                    producer_thread.join()

                    markdown_result = builder.build()
                    output_path = pdf_path.with_suffix(".md")
                    with open(output_path, "w", encoding="utf-8") as f:
                        f.write(markdown_result)

                    successful_files += 1
                    self.after(
                        0,
                        lambda path=output_path: self._append_preview(
                            f"\n\n[Saved to: {path}]\n"
                        )
                    )

                except Exception as e:
                    failed_files += 1
                    self.after(
                        0,
                        lambda name=pdf_path.name, err=str(e): self._append_preview(
                            f"\n\n[Failed to process {name}: {err}]\n"
                        )
                    )

            # Unload model after all files are processed
            ocr.unload_model()

            summary = f"Complete! {successful_files}/{total_files} files converted successfully"
            if failed_files > 0:
                summary += f" ({failed_files} failed)"

            self.after(0, lambda: self._progress_panel.show_complete(summary))
            self.after(
                0,
                lambda: messagebox.showinfo(
                    "Conversion Complete",
                    f"Processed {total_files} files:\n"
                    f"- Successful: {successful_files}\n"
                    f"- Failed: {failed_files}\n\n"
                    f"Output files saved next to original PDFs."
                )
            )

        except OllamaConnectionError as e:
            self.after(0, lambda: self._show_error(str(e)))
        except ModelNotFoundError as e:
            self.after(0, lambda: self._show_error(str(e)))
        except Exception as e:
            self.after(0, lambda: self._show_error(f"Conversion failed: {e}"))
        finally:
            self._is_converting = False
            self.after(0, lambda: self._convert_btn.configure(state="normal"))
            self.after(0, lambda: self._file_list.set_enabled(True))

    def _append_preview(self, text: str):
        """Append text to the preview.

        Args:
            text: Text to append
        """
        self._preview_text.insert("end", text)
        self._preview_text.see("end")

    def _show_error(self, message: str):
        """Show an error message.

        Args:
            message: Error message
        """
        self._progress_panel.show_error(message)
        messagebox.showerror("Error", message)

    def run(self):
        """Run the application."""
        self.mainloop()
