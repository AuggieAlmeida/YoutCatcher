"""
Interface principal da aplicação YoutCatcher usando CustomTkinter.
"""
import os
import platform
import queue
import subprocess
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Callable, Optional

import customtkinter as ctk

from controller.app_controller import AppController
from model.history_model import HistoryEntry
from model.video_model import DownloadResult, QualityOption, VideoInfo
from utils.logger import get_logger


APP_NAME = "YoutCatcher"
QUALITY_LABELS = {
    QualityOption.HIGH_QUALITY.value: "Alta qualidade (1080p)",
    QualityOption.MEDIUM_QUALITY.value: "Qualidade média (720p)",
    QualityOption.AUDIO_ONLY.value: "Apenas áudio (MP3)",
}
QUALITY_VALUES_BY_LABEL = {label: value for value, label in QUALITY_LABELS.items()}


class HistoryFrame(ctk.CTkFrame):
    """Frame para exibir e operar o histórico de downloads."""

    def __init__(self, parent, controller: AppController, **kwargs):
        super().__init__(parent, **kwargs)
        self.controller = controller
        self.logger = get_logger()
        self._entries_by_id: dict[str, HistoryEntry] = {}
        self._setup_ui()
        self._load_history()

    def _setup_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 8))
        header.grid_columnconfigure(0, weight=1)

        title_block = ctk.CTkFrame(header, fg_color="transparent")
        title_block.grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            title_block,
            text="Histórico",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).pack(anchor="w")
        ctk.CTkLabel(
            title_block,
            text="Downloads recentes e seus arquivos de destino",
            text_color=("gray35", "gray70"),
        ).pack(anchor="w", pady=(2, 0))

        actions = ctk.CTkFrame(header, fg_color="transparent")
        actions.grid(row=0, column=1, sticky="e")

        self.open_btn = ctk.CTkButton(
            actions,
            text="Abrir pasta",
            command=self._open_selected_folder,
            width=108,
        )
        self.open_btn.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions,
            text="Atualizar",
            command=self._load_history,
            width=96,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions,
            text="Limpar",
            command=self._clear_history,
            width=88,
            fg_color=("#8A1F2D", "#A83A48"),
            hover_color=("#731927", "#8E303C"),
        ).pack(side="left")

        table_frame = ctk.CTkFrame(self, fg_color=("white", "#171717"))
        table_frame.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        self._setup_tree_style()

        columns = ("title", "date", "quality", "status", "size")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)
        self.tree.heading("title", text="Título")
        self.tree.heading("date", text="Data")
        self.tree.heading("quality", text="Qualidade")
        self.tree.heading("status", text="Status")
        self.tree.heading("size", text="Tamanho")

        self.tree.column("title", width=320, minwidth=180)
        self.tree.column("date", width=135, minwidth=110, anchor="center")
        self.tree.column("quality", width=150, minwidth=120, anchor="center")
        self.tree.column("status", width=105, minwidth=90, anchor="center")
        self.tree.column("size", width=95, minwidth=80, anchor="e")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky="nsew", padx=(1, 0), pady=1)
        scrollbar.grid(row=0, column=1, sticky="ns", pady=1)

        self.empty_label = ctk.CTkLabel(
            table_frame,
            text="Nenhum download registrado ainda",
            text_color=("gray40", "gray65"),
        )

        self.tree.bind("<Double-1>", lambda _event: self._open_selected_folder())

    def _setup_tree_style(self) -> None:
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Treeview",
            background="#171717",
            foreground="#f4f4f5",
            fieldbackground="#171717",
            rowheight=32,
            borderwidth=0,
            font=("Arial", 11),
        )
        style.configure(
            "Treeview.Heading",
            background="#242424",
            foreground="#f4f4f5",
            relief="flat",
            font=("Arial", 11, "bold"),
        )
        style.map("Treeview", background=[("selected", "#1f6aa5")])

    def _load_history(self) -> None:
        try:
            for item in self.tree.get_children():
                self.tree.delete(item)

            downloads = self.controller.get_recent_downloads(50)
            self._entries_by_id = {download.id: download for download in downloads}

            for download in downloads:
                self.tree.insert(
                    "",
                    "end",
                    iid=download.id,
                    values=(
                        self._shorten(download.video_title, 70),
                        download.downloaded_at.strftime("%d/%m/%Y %H:%M"),
                        QUALITY_LABELS.get(download.quality, download.quality),
                        "Concluído" if download.success else "Falhou",
                        self._format_file_size(download.file_size),
                    ),
                )

            if downloads:
                self.empty_label.grid_forget()
                self.tree.grid()
            else:
                self.tree.grid_remove()
                self.empty_label.grid(row=0, column=0, sticky="nsew", padx=24, pady=24)
        except Exception as exc:
            self.logger.error(f"Erro ao carregar histórico: {exc}")
            messagebox.showerror("Erro", f"Erro ao carregar histórico: {exc}")

    def _format_file_size(self, size_bytes: Optional[int]) -> str:
        if not size_bytes:
            return "-"

        size = float(size_bytes)
        for unit in ("B", "KB", "MB", "GB"):
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"

    def _shorten(self, text: str, limit: int) -> str:
        if len(text) <= limit:
            return text
        return f"{text[: limit - 3]}..."

    def _selected_entry(self) -> Optional[HistoryEntry]:
        selection = self.tree.selection()
        if not selection:
            return None
        return self._entries_by_id.get(selection[0])

    def _open_selected_folder(self) -> None:
        entry = self._selected_entry()
        if not entry:
            messagebox.showinfo("Histórico", "Selecione um download no histórico.")
            return

        target = Path(entry.file_path)
        folder = target if target.is_dir() else target.parent
        if not folder.exists():
            messagebox.showwarning(
                "Pasta não encontrada",
                "A pasta desse download não existe mais.",
            )
            return

        self._open_path(folder)

    def _open_path(self, path: Path) -> None:
        try:
            system = platform.system()
            if system == "Windows":
                os.startfile(path)  # type: ignore[attr-defined]
            elif system == "Darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
        except Exception as exc:
            self.logger.error(f"Erro ao abrir pasta: {exc}")
            messagebox.showerror("Erro", f"Não foi possível abrir a pasta: {exc}")

    def _clear_history(self) -> None:
        if messagebox.askyesno("Confirmar", "Deseja limpar todo o histórico?"):
            self.controller.clear_history()
            self._load_history()


class MainView(ctk.CTk):
    """Interface principal da aplicação."""

    def __init__(self, controller: Optional[AppController] = None):
        super().__init__()

        self.controller = controller or AppController()
        self.logger = get_logger()
        self.current_video_info: Optional[VideoInfo] = None
        self._info_thread: Optional[threading.Thread] = None
        self._ui_thread_id = threading.get_ident()
        self._ui_queue: queue.Queue[Callable[[], None]] = queue.Queue()

        self.controller.set_progress_callback(
            lambda progress: self._run_on_ui(lambda: self._on_progress_update(progress))
        )
        self.controller.set_status_callback(
            lambda status: self._run_on_ui(lambda: self._on_status_update(status))
        )
        self.controller.set_download_complete_callback(
            lambda result: self._run_on_ui(lambda: self._on_download_complete(result))
        )

        self._setup_window()
        self._create_widgets()
        self._load_window_config()
        self._refresh_statistics()
        self._refresh_file_preview()
        self._poll_ui_queue()

        self.logger.info("Interface inicializada")

    def _setup_window(self) -> None:
        self.title(f"{APP_NAME} - Downloader de vídeos do YouTube")
        self.geometry("1080x760")
        self.minsize(940, 640)

        theme = self.controller.get_config("ui.theme", "system")
        ctk.set_appearance_mode(theme)
        ctk.set_default_color_theme("blue")
        self.protocol("WM_DELETE_WINDOW", self._on_closing)

    def _create_widgets(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text=APP_NAME,
            font=ctk.CTkFont(size=28, weight="bold"),
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            header,
            text="Baixe vídeos ou áudio com uma interface limpa e previsível.",
            text_color=("gray35", "gray70"),
            font=ctk.CTkFont(size=14),
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        theme_frame = ctk.CTkFrame(header, fg_color="transparent")
        theme_frame.grid(row=0, column=1, rowspan=2, sticky="e")
        ctk.CTkLabel(theme_frame, text="Tema").pack(anchor="e")
        self.theme_var = ctk.StringVar(value=self.controller.get_config("ui.theme", "system"))
        ctk.CTkSegmentedButton(
            theme_frame,
            values=["light", "dark", "system"],
            variable=self.theme_var,
            command=self._change_theme,
            width=210,
        ).pack(pady=(6, 0))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 20))
        body.grid_columnconfigure(0, weight=3, uniform="content")
        body.grid_columnconfigure(1, weight=2, uniform="content")
        body.grid_rowconfigure(1, weight=1)

        download_panel = ctk.CTkFrame(body, corner_radius=8)
        download_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 14), pady=(0, 14))
        download_panel.grid_columnconfigure(0, weight=1)
        self._create_download_panel(download_panel)

        side_panel = ctk.CTkFrame(body, corner_radius=8)
        side_panel.grid(row=0, column=1, sticky="nsew", pady=(0, 14))
        side_panel.grid_columnconfigure(0, weight=1)
        self._create_side_panel(side_panel)

        history_panel = ctk.CTkFrame(body, corner_radius=8)
        history_panel.grid(row=1, column=0, columnspan=2, sticky="nsew")
        history_panel.grid_columnconfigure(0, weight=1)
        history_panel.grid_rowconfigure(0, weight=1)
        self.history_widget = HistoryFrame(history_panel, self.controller)
        self.history_widget.grid(row=0, column=0, sticky="nsew")

    def _create_download_panel(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            parent,
            text="Novo download",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(18, 4))
        ctk.CTkLabel(
            parent,
            text="Cole uma URL do YouTube, confira os dados e escolha o formato.",
            text_color=("gray35", "gray70"),
        ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 14))

        ctk.CTkLabel(parent, text="URL do YouTube").grid(
            row=2, column=0, sticky="w", padx=18, pady=(0, 6)
        )
        self.url_entry = ctk.CTkEntry(
            parent,
            placeholder_text="https://www.youtube.com/watch?v=...",
            height=40,
        )
        self.url_entry.grid(row=3, column=0, sticky="ew", padx=18)

        form_row = ctk.CTkFrame(parent, fg_color="transparent")
        form_row.grid(row=4, column=0, sticky="ew", padx=18, pady=(14, 0))
        form_row.grid_columnconfigure(0, weight=1)
        form_row.grid_columnconfigure(1, weight=1)

        quality_box = ctk.CTkFrame(form_row, fg_color="transparent")
        quality_box.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkLabel(quality_box, text="Qualidade").pack(anchor="w", pady=(0, 6))
        default_quality = self.controller.get_config(
            "download.default_quality",
            QualityOption.HIGH_QUALITY.value,
        )
        self.quality_var = ctk.StringVar(
            value=QUALITY_LABELS.get(
                default_quality,
                QUALITY_LABELS[QualityOption.HIGH_QUALITY.value],
            )
        )
        self.quality_menu = ctk.CTkOptionMenu(
            quality_box,
            variable=self.quality_var,
            values=list(QUALITY_LABELS.values()),
            command=self._on_quality_change,
            height=40,
        )
        self.quality_menu.pack(fill="x")

        info_action_box = ctk.CTkFrame(form_row, fg_color="transparent")
        info_action_box.grid(row=0, column=1, sticky="ew", padx=(8, 0))
        ctk.CTkLabel(info_action_box, text="Dados do vídeo").pack(anchor="w", pady=(0, 6))
        self.info_btn = ctk.CTkButton(
            info_action_box,
            text="Buscar dados",
            command=self._fetch_video_info,
            height=40,
        )
        self.info_btn.pack(fill="x")

        destination = ctk.CTkFrame(parent, fg_color="transparent")
        destination.grid(row=5, column=0, sticky="ew", padx=18, pady=(14, 0))
        destination.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(destination, text="Pasta de destino").grid(
            row=0, column=0, sticky="w", pady=(0, 6)
        )
        self.output_dir_var = ctk.StringVar(value=self.controller.get_default_output_path())
        self.output_entry = ctk.CTkEntry(
            destination,
            textvariable=self.output_dir_var,
            height=40,
        )
        self.output_entry.grid(row=1, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkButton(
            destination,
            text="Escolher",
            command=self._browse_output_path,
            width=104,
            height=40,
        ).grid(row=1, column=1, sticky="e")

        self.file_preview_var = ctk.StringVar(value="")
        ctk.CTkLabel(
            parent,
            textvariable=self.file_preview_var,
            text_color=("gray35", "gray70"),
            wraplength=560,
            justify="left",
        ).grid(row=6, column=0, sticky="w", padx=18, pady=(8, 2))

        progress = ctk.CTkFrame(parent, fg_color="transparent")
        progress.grid(row=7, column=0, sticky="ew", padx=18, pady=(14, 0))
        progress.grid_columnconfigure(0, weight=1)

        self.progress_var = ctk.DoubleVar(value=0)
        self.progress_bar = ctk.CTkProgressBar(progress, variable=self.progress_var, height=16)
        self.progress_bar.grid(row=0, column=0, sticky="ew")
        self.progress_text = ctk.StringVar(value="0%")
        ctk.CTkLabel(progress, textvariable=self.progress_text, width=48).grid(
            row=0, column=1, sticky="e", padx=(10, 0)
        )

        self.status_var = ctk.StringVar(value="Pronto para baixar")
        ctk.CTkLabel(
            parent,
            textvariable=self.status_var,
            text_color=("gray30", "gray72"),
            wraplength=560,
            justify="left",
        ).grid(row=8, column=0, sticky="w", padx=18, pady=(8, 0))

        controls = ctk.CTkFrame(parent, fg_color="transparent")
        controls.grid(row=9, column=0, sticky="ew", padx=18, pady=18)
        controls.grid_columnconfigure(0, weight=1)

        self.download_btn = ctk.CTkButton(
            controls,
            text="Baixar",
            command=self._start_download,
            height=42,
            font=ctk.CTkFont(size=15, weight="bold"),
        )
        self.download_btn.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.cancel_btn = ctk.CTkButton(
            controls,
            text="Cancelar",
            command=self._cancel_download,
            height=42,
            width=110,
            state="disabled",
            fg_color=("#545454", "#3a3a3a"),
            hover_color=("#454545", "#303030"),
        )
        self.cancel_btn.grid(row=0, column=1, sticky="e", padx=(0, 8))
        ctk.CTkButton(
            controls,
            text="Limpar",
            command=self._clear_form,
            height=42,
            width=96,
        ).grid(row=0, column=2, sticky="e")

    def _create_side_panel(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            parent,
            text="Resumo do vídeo",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(18, 12))

        self.video_title_var = ctk.StringVar(value="Nenhum vídeo carregado")
        self.video_meta_var = ctk.StringVar(value="Cole uma URL e busque os dados para revisar antes de baixar.")
        ctk.CTkLabel(
            parent,
            textvariable=self.video_title_var,
            font=ctk.CTkFont(size=16, weight="bold"),
            wraplength=360,
            justify="left",
        ).grid(row=1, column=0, sticky="ew", padx=18)
        ctk.CTkLabel(
            parent,
            textvariable=self.video_meta_var,
            text_color=("gray35", "gray70"),
            wraplength=360,
            justify="left",
        ).grid(row=2, column=0, sticky="ew", padx=18, pady=(8, 18))

        stats_frame = ctk.CTkFrame(parent, fg_color=("white", "#171717"), corner_radius=8)
        stats_frame.grid(row=3, column=0, sticky="ew", padx=18, pady=(0, 14))
        stats_frame.grid_columnconfigure((0, 1), weight=1)

        self.total_downloads_var = ctk.StringVar(value="0")
        self.success_rate_var = ctk.StringVar(value="0%")
        self.total_size_var = ctk.StringVar(value="0 MB")

        self._stat_cell(stats_frame, "Downloads", self.total_downloads_var, 0, 0)
        self._stat_cell(stats_frame, "Sucesso", self.success_rate_var, 0, 1)
        self._stat_cell(stats_frame, "Tamanho total", self.total_size_var, 1, 0, colspan=2)

        ctk.CTkButton(
            parent,
            text="Abrir pasta padrão",
            command=self._open_default_folder,
            height=38,
        ).grid(row=4, column=0, sticky="ew", padx=18, pady=(0, 18))

    def _stat_cell(
        self,
        parent: ctk.CTkFrame,
        label: str,
        value_var: ctk.StringVar,
        row: int,
        column: int,
        colspan: int = 1,
    ) -> None:
        cell = ctk.CTkFrame(parent, fg_color="transparent")
        cell.grid(row=row, column=column, columnspan=colspan, sticky="ew", padx=14, pady=12)
        ctk.CTkLabel(cell, text=label, text_color=("gray35", "gray70")).pack(anchor="w")
        ctk.CTkLabel(
            cell,
            textvariable=value_var,
            font=ctk.CTkFont(size=19, weight="bold"),
        ).pack(anchor="w", pady=(2, 0))

    def _run_on_ui(self, callback: Callable[[], None]) -> None:
        if threading.get_ident() == self._ui_thread_id:
            self._execute_ui_callback(callback)
            return

        self._ui_queue.put(callback)

    def _execute_ui_callback(self, callback: Callable[[], None]) -> None:
        try:
            callback()
        except tk.TclError:
            pass
        except Exception as exc:
            self.logger.error(f"Erro ao atualizar a interface: {exc}", exc_info=True)

    def _poll_ui_queue(self) -> None:
        try:
            while True:
                self._execute_ui_callback(self._ui_queue.get_nowait())
        except queue.Empty:
            pass
        except tk.TclError:
            pass
        finally:
            try:
                self.after(50, self._poll_ui_queue)
            except tk.TclError:
                pass

    def _set_busy(
        self,
        busy: bool,
        status: Optional[str] = None,
        allow_cancel: bool = False,
    ) -> None:
        self.download_btn.configure(state="disabled" if busy else "normal")
        self.info_btn.configure(state="disabled" if busy else "normal")
        self.cancel_btn.configure(state="normal" if busy and allow_cancel else "disabled")
        if status:
            self.status_var.set(status)

    def _fetch_video_info(self) -> None:
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showerror("Erro", "Insira uma URL do YouTube.")
            return

        self._set_busy(True, "Buscando dados do vídeo...")

        def worker() -> None:
            success, video_info, error = self.controller.get_video_info(url)
            self._run_on_ui(lambda: self._finish_video_info(success, video_info, error))

        self._info_thread = threading.Thread(target=worker, daemon=True)
        self._info_thread.start()

    def _finish_video_info(
        self,
        success: bool,
        video_info: Optional[VideoInfo],
        error: Optional[str],
    ) -> None:
        self._set_busy(False)
        if not success or not video_info:
            self.status_var.set("Não foi possível carregar os dados do vídeo.")
            messagebox.showerror("Erro", f"Erro ao obter informações do vídeo:\n{error}")
            return

        self.current_video_info = video_info
        self._show_video_info(video_info)
        self._refresh_file_preview()
        self.status_var.set("Dados carregados. Revise o destino e inicie o download.")

    def _show_video_info(self, video_info: VideoInfo) -> None:
        self.video_title_var.set(video_info.title)
        meta = []
        if video_info.uploader:
            meta.append(f"Canal: {video_info.uploader}")
        if video_info.duration:
            meta.append(f"Duração: {self._format_duration(video_info.duration)}")
        if video_info.view_count is not None:
            meta.append(f"Visualizações: {video_info.view_count:,}".replace(",", "."))
        self.video_meta_var.set("\n".join(meta) if meta else "Dados básicos carregados.")

    def _format_duration(self, seconds: int) -> str:
        minutes, sec = divmod(seconds, 60)
        hours, minutes = divmod(minutes, 60)
        if hours:
            return f"{hours}h {minutes:02d}min {sec:02d}s"
        return f"{minutes}min {sec:02d}s"

    def _build_output_path(self, output_dir: str, title: str, quality: str) -> str:
        base_dir = Path(output_dir).expanduser()
        safe_title = self.controller.validator.validate_and_sanitize_filename(title)
        safe_title = Path(safe_title).stem[:120] or "video"
        extension = ".mp3" if quality == QualityOption.AUDIO_ONLY.value else ".mp4"
        candidate = base_dir / f"{safe_title}{extension}"
        counter = 1
        while candidate.exists():
            candidate = base_dir / f"{safe_title}_{counter}{extension}"
            counter += 1
        return str(candidate)

    def _refresh_file_preview(self) -> None:
        title = self.current_video_info.title if self.current_video_info else "video"
        path = self._build_output_path(
            self.output_dir_var.get(),
            title,
            self._selected_quality_value(),
        )
        self.file_preview_var.set(f"Arquivo previsto: {path}")

    def _on_quality_change(self, _quality: str) -> None:
        self._refresh_file_preview()

    def _selected_quality_value(self) -> str:
        return QUALITY_VALUES_BY_LABEL.get(
            self.quality_var.get(),
            QualityOption.HIGH_QUALITY.value,
        )

    def _browse_output_path(self) -> None:
        initial_dir = self.output_dir_var.get()
        if not Path(initial_dir).expanduser().exists():
            initial_dir = str(Path.home())

        folder = filedialog.askdirectory(
            title="Selecionar pasta de destino",
            initialdir=initial_dir,
        )
        if folder:
            self.output_dir_var.set(folder)
            self._refresh_file_preview()

    def _start_download(self) -> None:
        url = self.url_entry.get().strip()
        quality = self._selected_quality_value()
        output_dir = self.output_dir_var.get().strip()

        if not url:
            messagebox.showerror("Erro", "Insira uma URL do YouTube.")
            return
        if not output_dir:
            messagebox.showerror("Erro", "Selecione uma pasta de destino.")
            return

        self.progress_var.set(0)
        self.progress_text.set("0%")
        self._set_busy(True, "Preparando download...", allow_cancel=True)

        def worker() -> None:
            success, video_info, error = self.controller.get_video_info(url)
            if not success or not video_info:
                self._run_on_ui(lambda: self._on_download_started(False, error))
                return

            output_path = self._build_output_path(output_dir, video_info.title, quality)
            self._run_on_ui(lambda: self._prepare_download_ui(video_info, output_path))
            started, start_error = self.controller.start_download(url, quality, output_path)
            self._run_on_ui(lambda: self._on_download_started(started, start_error))

        threading.Thread(target=worker, daemon=True).start()

    def _prepare_download_ui(self, video_info: VideoInfo, output_path: str) -> None:
        self.current_video_info = video_info
        self._show_video_info(video_info)
        self.file_preview_var.set(f"Arquivo previsto: {output_path}")

    def _on_download_started(self, success: bool, error: Optional[str]) -> None:
        if not success:
            self._set_busy(False)
            self.progress_var.set(0)
            self.progress_text.set("0%")
            self.status_var.set("Erro ao iniciar download.")
            messagebox.showerror("Erro", f"Erro ao iniciar download:\n{error}")
            return

        self.status_var.set("Download iniciado.")

    def _cancel_download(self) -> None:
        if self.controller.cancel_download():
            self.status_var.set("Cancelando download...")
            self.cancel_btn.configure(state="disabled")

    def _clear_form(self) -> None:
        self.url_entry.delete(0, "end")
        self.current_video_info = None
        self.video_title_var.set("Nenhum vídeo carregado")
        self.video_meta_var.set("Cole uma URL e busque os dados para revisar antes de baixar.")
        self.progress_var.set(0)
        self.progress_text.set("0%")
        self.status_var.set("Pronto para baixar")
        self._refresh_file_preview()

    def _on_progress_update(self, progress: float) -> None:
        progress = max(0.0, min(100.0, progress))
        self.progress_var.set(progress / 100.0)
        self.progress_text.set(f"{progress:.0f}%")
        self.status_var.set(f"Baixando... {progress:.1f}%")

    def _on_status_update(self, status: str) -> None:
        if not self.controller.is_downloading() or "Erro" in status or "concluído" in status:
            self.status_var.set(status)

    def _on_download_complete(self, result: DownloadResult) -> None:
        self._set_busy(False)

        if result.success:
            self.progress_var.set(1.0)
            self.progress_text.set("100%")
            self.status_var.set("Download concluído.")
            file_size_mb = result.file_size / (1024 * 1024) if result.file_size else 0
            messagebox.showinfo(
                "Download concluído",
                (
                    "Arquivo salvo com sucesso.\n\n"
                    f"Arquivo: {os.path.basename(result.file_path or '')}\n"
                    f"Tamanho: {file_size_mb:.1f} MB\n"
                    f"Duração: {(result.download_duration or 0):.1f}s"
                ),
            )
            self.url_entry.delete(0, "end")
        else:
            self.progress_var.set(0)
            self.progress_text.set("0%")
            if result.error_message and "cancelado" in result.error_message.lower():
                self.status_var.set("Download cancelado.")
            else:
                self.status_var.set(f"Erro: {result.error_message}")
                messagebox.showerror("Erro", f"Erro no download:\n{result.error_message}")

        self.history_widget._load_history()
        self._refresh_statistics()
        self._refresh_file_preview()

    def _refresh_statistics(self) -> None:
        stats = self.controller.get_download_statistics()
        total = stats.get("total_downloads", 0)
        success_rate = stats.get("success_rate", 0.0)
        total_size = stats.get("total_size", 0)

        self.total_downloads_var.set(str(total))
        self.success_rate_var.set(f"{success_rate:.0f}%")
        self.total_size_var.set(self._format_size(total_size))

    def _format_size(self, size_bytes: int) -> str:
        size = float(size_bytes or 0)
        for unit in ("B", "KB", "MB", "GB"):
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"

    def _open_default_folder(self) -> None:
        folder = Path(self.controller.get_default_output_path())
        folder.mkdir(parents=True, exist_ok=True)
        self.history_widget._open_path(folder)

    def _change_theme(self, theme: str) -> None:
        ctk.set_appearance_mode(theme)
        self.controller.set_config("ui.theme", theme)

    def _load_window_config(self) -> None:
        if self.controller.get_config("ui.remember_window_position", True):
            width = self.controller.get_config("ui.window_size.width", 1080)
            height = self.controller.get_config("ui.window_size.height", 760)
            x = self.controller.get_config("ui.window_position.x", 160)
            y = self.controller.get_config("ui.window_position.y", 80)
            self.geometry(f"{width}x{height}+{x}+{y}")

    def _save_window_config(self) -> None:
        if not self.controller.get_config("ui.remember_window_position", True):
            return

        geometry = self.geometry()
        parts = geometry.split("+")
        size_parts = parts[0].split("x")
        if len(parts) < 3 or len(size_parts) < 2:
            return

        self.controller.set_config("ui.window_size.width", int(size_parts[0]))
        self.controller.set_config("ui.window_size.height", int(size_parts[1]))
        self.controller.set_config("ui.window_position.x", int(parts[1]))
        self.controller.set_config("ui.window_position.y", int(parts[2]))

    def _on_closing(self) -> None:
        self._save_window_config()
        self.controller.shutdown()
        self.destroy()

    def run(self) -> None:
        self.logger.info("Iniciando interface gráfica")
        self.mainloop()
