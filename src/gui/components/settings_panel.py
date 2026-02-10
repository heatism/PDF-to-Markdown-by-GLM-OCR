"""Settings panel component."""

from typing import Optional, Callable

import customtkinter as ctk

from src.utils.config import AppConfig, ProcessingMode, MODE_PRESETS


class SettingsPanel(ctk.CTkToplevel):
    """Settings dialog window."""

    def __init__(
        self,
        master,
        config: AppConfig,
        on_save: Optional[Callable[[AppConfig], None]] = None,
        **kwargs
    ):
        """Initialize settings panel.

        Args:
            master: Parent widget
            config: Current configuration
            on_save: Callback when settings are saved
            **kwargs: Additional window arguments
        """
        super().__init__(master, **kwargs)
        self._config = config
        self._on_save = on_save

        self.title("Settings")
        self.geometry("450x430")
        self.resizable(False, False)

        self.transient(master)
        self.grab_set()

        self._setup_ui()
        self._load_values()

    def _setup_ui(self):
        """Set up the UI components."""
        self.grid_columnconfigure(1, weight=1)

        # Row 0: Processing mode selector
        ctk.CTkLabel(self, text="Mode:").grid(
            row=0, column=0, padx=20, pady=(20, 10), sticky="w"
        )
        self._mode_var = ctk.StringVar(value="Quality")
        self._mode_selector = ctk.CTkSegmentedButton(
            self,
            values=["Speed", "Quality"],
            variable=self._mode_var,
            command=self._on_mode_change,
        )
        self._mode_selector.grid(row=0, column=1, padx=20, pady=(20, 10), sticky="w")

        ctk.CTkLabel(self, text="Ollama Host:").grid(
            row=1, column=0, padx=20, pady=10, sticky="w"
        )
        self._host_entry = ctk.CTkEntry(self, width=280)
        self._host_entry.grid(row=1, column=1, padx=20, pady=10, sticky="ew")

        ctk.CTkLabel(self, text="Model:").grid(
            row=2, column=0, padx=20, pady=10, sticky="w"
        )
        self._model_entry = ctk.CTkEntry(self, width=280)
        self._model_entry.grid(row=2, column=1, padx=20, pady=10, sticky="ew")

        ctk.CTkLabel(self, text="DPI:").grid(
            row=3, column=0, padx=20, pady=10, sticky="w"
        )
        self._dpi_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._dpi_frame.grid(row=3, column=1, padx=20, pady=10, sticky="w")

        self._dpi_slider = ctk.CTkSlider(
            self._dpi_frame,
            from_=72,
            to=600,
            number_of_steps=22,
            width=200,
            command=self._on_dpi_change,
        )
        self._dpi_slider.pack(side="left", padx=(0, 10))

        self._dpi_label = ctk.CTkLabel(self._dpi_frame, text="300", width=40)
        self._dpi_label.pack(side="left")

        ctk.CTkLabel(self, text="Theme:").grid(
            row=4, column=0, padx=20, pady=10, sticky="w"
        )
        self._theme_var = ctk.StringVar(value="dark")
        self._theme_menu = ctk.CTkOptionMenu(
            self,
            values=["dark", "light", "system"],
            variable=self._theme_var,
            width=150,
        )
        self._theme_menu.grid(row=4, column=1, padx=20, pady=10, sticky="w")

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=5, column=0, columnspan=2, pady=30)

        ctk.CTkButton(btn_frame, text="Save", width=100, command=self._save).pack(
            side="left", padx=10
        )
        ctk.CTkButton(
            btn_frame, text="Cancel", width=100, command=self.destroy
        ).pack(side="left", padx=10)

    def _load_values(self):
        """Load current configuration values into the form."""
        mode_display = "Quality"
        if self._config.processing_mode == ProcessingMode.SPEED.value:
            mode_display = "Speed"
        self._mode_var.set(mode_display)
        self._mode_selector.set(mode_display)

        self._host_entry.insert(0, self._config.ollama_host)
        self._model_entry.insert(0, self._config.model_name)
        self._dpi_slider.set(self._config.dpi)
        self._dpi_label.configure(text=str(self._config.dpi))
        self._theme_var.set(self._config.theme)

    def _on_mode_change(self, value: str):
        """Handle processing mode change. Updates DPI slider to preset value."""
        if value == "Speed":
            preset = MODE_PRESETS[ProcessingMode.SPEED]
        else:
            preset = MODE_PRESETS[ProcessingMode.QUALITY]
        self._dpi_slider.set(preset.dpi)
        self._dpi_label.configure(text=str(preset.dpi))

    def _on_dpi_change(self, value):
        """Handle DPI slider change."""
        dpi = int(value)
        self._dpi_label.configure(text=str(dpi))

    def _save(self):
        """Save the settings."""
        mode_display = self._mode_var.get()
        if mode_display == "Speed":
            self._config.processing_mode = ProcessingMode.SPEED.value
        else:
            self._config.processing_mode = ProcessingMode.QUALITY.value

        self._config.ollama_host = self._host_entry.get().strip()
        self._config.model_name = self._model_entry.get().strip()
        self._config.dpi = int(self._dpi_slider.get())
        self._config.theme = self._theme_var.get()

        self._config.save()

        if self._on_save:
            self._on_save(self._config)

        self.destroy()
