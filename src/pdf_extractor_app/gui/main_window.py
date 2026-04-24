"""Main Tkinter window for the desktop app."""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, ttk
from tkinter.scrolledtext import ScrolledText

from ..application.workflow import WorkflowCoordinator
from ..config.settings import AppConfig
from ..domain.models import AppInputs
from ..services.i18n_service import LocalizationService
from .dialogs import show_error, show_info
from .presentation import build_language_options, build_summary_text, has_required_inputs


class MainWindow:
    """Single-window Tkinter application shell."""

    def __init__(
        self,
        *,
        config: AppConfig,
        localizer: LocalizationService,
        workflow: WorkflowCoordinator,
    ) -> None:
        self._config = config
        self._localizer = localizer
        self._workflow = workflow

        self._root = tk.Tk()
        self._root.geometry("860x620")
        self._root.minsize(760, 520)

        self._language_var = tk.StringVar()
        self._pdf_folder_var = tk.StringVar()
        self._template_path_var = tk.StringVar()
        self._output_path_var = tk.StringVar()
        self._summary_var = tk.StringVar()

        self._widgets: dict[str, tk.Widget] = {}
        self._language_by_label: dict[str, str] = {}
        self._build()
        self._bind_state_updates()
        self._refresh_language_options()
        self._apply_translations()
        self._update_run_state()

    def run(self) -> None:
        """Start the Tkinter event loop."""
        self._root.mainloop()

    def _build(self) -> None:
        self._root.columnconfigure(0, weight=1)
        self._root.rowconfigure(0, weight=1)

        container = ttk.Frame(self._root, padding=16)
        container.grid(sticky="nsew")
        container.columnconfigure(0, weight=1)
        container.rowconfigure(3, weight=1)

        header = ttk.Frame(container)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        header.columnconfigure(2, weight=1)

        language_label = ttk.Label(header)
        language_label.grid(row=0, column=0, sticky="w")
        self._widgets["label.language"] = language_label

        self._language_box = ttk.Combobox(
            header,
            state="readonly",
            textvariable=self._language_var,
            width=16,
        )
        self._language_box.grid(row=0, column=1, sticky="w", padx=(8, 0))
        self._language_box.bind("<<ComboboxSelected>>", self._on_language_changed)

        title_label = ttk.Label(header, font=("Segoe UI", 16, "bold"))
        title_label.grid(row=1, column=0, columnspan=3, sticky="w", pady=(10, 0))
        self._widgets["app.title"] = title_label

        fields = ttk.LabelFrame(container)
        fields.grid(row=1, column=0, sticky="ew")
        fields.columnconfigure(1, weight=1)
        self._widgets["section.inputs"] = fields

        self._create_path_row(
            fields,
            0,
            "label.pdf_folder",
            self._pdf_folder_var,
            self._choose_pdf_folder,
        )
        self._create_path_row(
            fields,
            1,
            "label.template_workbook",
            self._template_path_var,
            self._choose_template,
        )
        self._create_path_row(
            fields,
            2,
            "label.output_workbook",
            self._output_path_var,
            self._choose_output,
        )

        action_frame = ttk.Frame(container)
        action_frame.grid(row=2, column=0, sticky="ew", pady=12)

        run_button = ttk.Button(action_frame, command=self._run_workflow)
        run_button.grid(row=0, column=0, sticky="w")
        self._widgets["button.run"] = run_button

        clear_button = ttk.Button(action_frame, command=self._clear_log)
        clear_button.grid(row=0, column=1, sticky="w", padx=(8, 0))
        self._widgets["button.clear_log"] = clear_button

        log_frame = ttk.LabelFrame(container)
        log_frame.grid(row=3, column=0, sticky="nsew")
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        self._widgets["section.log"] = log_frame

        self._log_widget = ScrolledText(log_frame, wrap="word", state="disabled", height=20)
        self._log_widget.grid(row=0, column=0, sticky="nsew")

        summary_frame = ttk.Frame(container)
        summary_frame.grid(row=4, column=0, sticky="ew", pady=(8, 0))
        summary_frame.columnconfigure(1, weight=1)

        summary_label = ttk.Label(summary_frame)
        summary_label.grid(row=0, column=0, sticky="w", padx=(0, 8))
        self._widgets["label.summary"] = summary_label

        summary_value = ttk.Label(summary_frame, textvariable=self._summary_var, anchor="w")
        summary_value.grid(row=0, column=1, sticky="ew")

    def _create_path_row(
        self,
        parent: ttk.Widget,
        row: int,
        label_key: str,
        variable: tk.StringVar,
        browse_command: object,
    ) -> None:
        label = ttk.Label(parent)
        label.grid(row=row, column=0, sticky="w", padx=(10, 8), pady=8)
        self._widgets[label_key] = label

        entry = ttk.Entry(parent, textvariable=variable)
        entry.grid(row=row, column=1, sticky="ew", pady=8)

        button_key = f"{label_key}.browse"
        button = ttk.Button(parent, command=browse_command)
        button.grid(row=row, column=2, sticky="w", padx=8, pady=8)
        self._widgets[button_key] = button

    def _bind_state_updates(self) -> None:
        for variable in (
            self._pdf_folder_var,
            self._template_path_var,
            self._output_path_var,
        ):
            variable.trace_add("write", self._on_form_state_changed)

    def _current_inputs(self) -> AppInputs:
        return AppInputs(
            pdf_folder=self._pdf_folder_var.get(),
            template_workbook=self._template_path_var.get(),
            output_workbook=self._output_path_var.get(),
            language=self._localizer.language,
        )

    def _refresh_language_options(self) -> None:
        options = build_language_options(self._localizer)
        self._language_by_label = {option.label: option.code for option in options}
        self._language_box.configure(values=[option.label for option in options])
        target_code = self._localizer.language
        for option in options:
            if option.code == target_code:
                self._language_var.set(option.label)
                break

    def _apply_translations(self) -> None:
        self._root.title(self._localizer.translate("app.title"))
        self._widgets["label.language"].configure(text=self._localizer.translate("label.language"))
        self._widgets["app.title"].configure(text=self._localizer.translate("app.title"))
        self._widgets["section.inputs"].configure(text=self._localizer.translate("section.inputs"))
        self._widgets["label.pdf_folder"].configure(text=self._localizer.translate("label.pdf_folder"))
        self._widgets["label.template_workbook"].configure(
            text=self._localizer.translate("label.template_workbook")
        )
        self._widgets["label.output_workbook"].configure(
            text=self._localizer.translate("label.output_workbook")
        )
        self._widgets["label.pdf_folder.browse"].configure(text=self._localizer.translate("button.browse"))
        self._widgets["label.template_workbook.browse"].configure(
            text=self._localizer.translate("button.browse")
        )
        self._widgets["label.output_workbook.browse"].configure(
            text=self._localizer.translate("button.save_as")
        )
        self._widgets["button.clear_log"].configure(text=self._localizer.translate("button.clear_log"))
        self._widgets["section.log"].configure(text=self._localizer.translate("section.log"))
        self._widgets["label.summary"].configure(text=self._localizer.translate("label.summary"))
        self._update_run_state()

    def _on_language_changed(self, _event: object | None = None) -> None:
        selected_label = self._language_var.get()
        language_code = self._language_by_label.get(selected_label)
        if language_code is None:
            return

        self._localizer.set_language(language_code)
        self._refresh_language_options()
        self._apply_translations()

    def _on_form_state_changed(self, *_args: object) -> None:
        self._update_run_state()

    def _choose_pdf_folder(self) -> None:
        selected = filedialog.askdirectory(
            title=self._localizer.translate("filedialog.pdf_folder.title")
        )
        if selected:
            self._pdf_folder_var.set(selected)

    def _choose_template(self) -> None:
        selected = filedialog.askopenfilename(
            title=self._localizer.translate("filedialog.template.title"),
            filetypes=[
                (
                    self._localizer.translate("filetype.excel_workbook"),
                    "*.xlsx",
                ),
                (
                    self._localizer.translate("filetype.all_files"),
                    "*.*",
                ),
            ],
        )
        if selected:
            self._template_path_var.set(selected)

    def _choose_output(self) -> None:
        selected = filedialog.asksaveasfilename(
            title=self._localizer.translate("filedialog.output.title"),
            defaultextension=".xlsx",
            filetypes=[
                (
                    self._localizer.translate("filetype.excel_workbook"),
                    "*.xlsx",
                )
            ],
        )
        if selected:
            self._output_path_var.set(selected)

    def _run_workflow(self) -> None:
        inputs = self._current_inputs()
        if not has_required_inputs(inputs):
            message = build_summary_text(self._localizer, inputs)
            self._summary_var.set(message)
            show_error(
                self._localizer.translate("dialog.error.title"),
                message,
            )
            return

        self._set_running_state(True)
        self._clear_log()
        try:
            result = self._workflow.run(inputs, log_handler=self._append_log)
        except Exception as exc:
            message = self._localizer.translate(
                "dialog.unexpected_error.message",
                reason=str(exc),
            )
            self._summary_var.set(message)
            self._append_log(message)
            show_error(self._localizer.translate("dialog.error.title"), message)
            return
        finally:
            self._set_running_state(False)

        self._summary_var.set(result.message)
        if result.success:
            show_info(
                self._localizer.translate("dialog.success.title"),
                result.message,
            )
            return

        show_error(
            self._localizer.translate("dialog.error.title"),
            result.message,
        )

    def _set_running_state(self, running: bool) -> None:
        run_state = "disabled" if running or not has_required_inputs(self._current_inputs()) else "normal"
        clear_state = "disabled" if running else "normal"
        self._widgets["button.run"].configure(
            state=run_state,
            text=self._localizer.translate("button.running" if running else "button.run"),
        )
        self._widgets["button.clear_log"].configure(state=clear_state)
        self._language_box.configure(state="disabled" if running else "readonly")
        self._root.update_idletasks()

    def _update_run_state(self) -> None:
        self._set_running_state(False)
        self._summary_var.set(build_summary_text(self._localizer, self._current_inputs()))

    def _append_log(self, message: str) -> None:
        self._log_widget.configure(state="normal")
        self._log_widget.insert("end", f"{message}\n")
        self._log_widget.see("end")
        self._log_widget.configure(state="disabled")
        self._root.update_idletasks()

    def _clear_log(self) -> None:
        self._log_widget.configure(state="normal")
        self._log_widget.delete("1.0", "end")
        self._log_widget.configure(state="disabled")
