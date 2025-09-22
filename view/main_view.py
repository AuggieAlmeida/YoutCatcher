"""
Interface principal da aplicação AugCatcher usando CustomTkinter.
"""
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import customtkinter as ctk
from typing import Optional, Callable, Dict, Any
import threading
import os
from pathlib import Path

from controller.app_controller import AppController
from model.video_model import DownloadResult, QualityOption
from model.history_model import HistoryEntry
from utils.logger import get_logger


class HistoryFrame(ctk.CTkFrame):
    """Frame para exibir o histórico de downloads."""
    
    def __init__(self, parent, controller: AppController, **kwargs):
        super().__init__(parent, **kwargs)
        self.controller = controller
        self.logger = get_logger()
        self._setup_ui()
        self._load_history()
    
    def _setup_ui(self):
        """Configura a interface do histórico."""
        # Título
        title_label = ctk.CTkLabel(
            self, 
            text="Histórico de Downloads",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=(10, 5))
        
        # Frame de controles
        controls_frame = ctk.CTkFrame(self)
        controls_frame.pack(fill="x", padx=10, pady=5)
        
        # Botão de atualizar
        refresh_btn = ctk.CTkButton(
            controls_frame,
            text="Atualizar",
            command=self._load_history,
            width=100
        )
        refresh_btn.pack(side="left", padx=5)
        
        # Botão de limpar
        clear_btn = ctk.CTkButton(
            controls_frame,
            text="Limpar",
            command=self._clear_history,
            width=100
        )
        clear_btn.pack(side="left", padx=5)
        
        # Frame da tabela
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Treeview para o histórico
        columns = ("Título", "Data", "Qualidade", "Status", "Tamanho")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)
        
        # Configura colunas
        self.tree.heading("Título", text="Título")
        self.tree.heading("Data", text="Data")
        self.tree.heading("Qualidade", text="Qualidade")
        self.tree.heading("Status", text="Status")
        self.tree.heading("Tamanho", text="Tamanho")
        
        self.tree.column("Título", width=200)
        self.tree.column("Data", width=120)
        self.tree.column("Qualidade", width=100)
        self.tree.column("Status", width=80)
        self.tree.column("Tamanho", width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind duplo clique
        self.tree.bind("<Double-1>", self._on_item_double_click)
    
    def _load_history(self):
        """Carrega o histórico de downloads."""
        try:
            # Limpa a tabela
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Obtém os downloads recentes
            downloads = self.controller.get_recent_downloads(20)
            
            for download in downloads:
                # Formata a data
                date_str = download.downloaded_at.strftime("%d/%m/%Y %H:%M")
                
                # Formata o tamanho
                size_str = self._format_file_size(download.file_size) if download.file_size else "-"
                
                # Status
                status = "✓" if download.success else "✗"
                
                # Insere na tabela
                item_id = self.tree.insert("", "end", values=(
                    download.video_title[:50] + "..." if len(download.video_title) > 50 else download.video_title,
                    date_str,
                    download.quality,
                    status,
                    size_str
                ), tags=(str(download.id),))
        
        except Exception as e:
            self.logger.error(f"Erro ao carregar histórico: {str(e)}")
            messagebox.showerror("Erro", f"Erro ao carregar histórico: {str(e)}")
    
    def _format_file_size(self, size_bytes: Optional[int]) -> str:
        """Formata o tamanho do arquivo."""
        if not size_bytes:
            return "-"
        
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        
        return f"{size_bytes:.1f} TB"
    
    def _clear_history(self):
        """Limpa o histórico."""
        if messagebox.askyesno("Confirmar", "Deseja realmente limpar todo o histórico?"):
            self.controller.clear_history()
            self._load_history()
    
    def _on_item_double_click(self, event):
        """Evento de duplo clique em um item."""
        selection = self.tree.selection()
        if not selection:
            return
        
        item = selection[0]
        download_id = self.tree.set(item, "download_id")
        
        # TODO: Implementar ação de duplo clique (abrir pasta, etc.)
        pass


class MainView(ctk.CTk):
    """Interface principal da aplicação."""
    
    def __init__(self):
        super().__init__()
        
        # Inicializa o controller
        self.controller = AppController()
        self.logger = get_logger()
        
        # Configura callbacks
        self.controller.set_progress_callback(self._on_progress_update)
        self.controller.set_status_callback(self._on_status_update)
        self.controller.set_download_complete_callback(self._on_download_complete)
        
        # Configura a janela
        self._setup_window()
        
        # Cria a interface
        self._create_widgets()
        
        # Carrega configurações da janela
        self._load_window_config()
        
        self.logger.info("Interface inicializada")
    
    def _setup_window(self):
        """Configura a janela principal."""
        self.title("YoutCatcher - Downloader de Vídeos do YouTube")
        self.geometry("800x600")
        
        # Configura o tema
        theme = self.controller.get_config('ui.theme', 'system')
        ctk.set_appearance_mode(theme)
        
        # Configura a cor
        ctk.set_default_color_theme("blue")
        
        # Configura o protocolo de fechamento
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _create_widgets(self):
        """Cria os widgets da interface."""
        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Título
        title_label = ctk.CTkLabel(
            main_frame,
            text="AugCatcher",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=(10, 20))
        
        # Frame de entrada
        input_frame = ctk.CTkFrame(main_frame)
        input_frame.pack(fill="x", padx=10, pady=5)
        
        # URL
        url_label = ctk.CTkLabel(input_frame, text="URL do YouTube:")
        url_label.pack(anchor="w", padx=10, pady=(10, 5))
        
        self.url_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Cole aqui o link do vídeo do YouTube...",
            height=35
        )
        self.url_entry.pack(fill="x", padx=10, pady=(0, 10))
        
        # Frame de opções
        options_frame = ctk.CTkFrame(main_frame)
        options_frame.pack(fill="x", padx=10, pady=5)
        
        # Qualidade
        quality_label = ctk.CTkLabel(options_frame, text="Qualidade:")
        quality_label.pack(anchor="w", padx=10, pady=(10, 5))
        
        self.quality_var = ctk.StringVar(value="high_quality")
        self.quality_menu = ctk.CTkOptionMenu(
            options_frame,
            variable=self.quality_var,
            values=["high_quality", "medium_quality", "audio_only"],
            command=self._on_quality_change
        )
        self.quality_menu.pack(anchor="w", padx=10, pady=(0, 10))
        
        # Pasta de destino
        output_label = ctk.CTkLabel(options_frame, text="Pasta de destino:")
        output_label.pack(anchor="w", padx=10, pady=(10, 5))
        
        output_path_frame = ctk.CTkFrame(options_frame)
        output_path_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        self.output_path_var = ctk.StringVar(value=self.controller.get_default_output_path())
        self.output_entry = ctk.CTkEntry(
            output_path_frame,
            textvariable=self.output_path_var,
            height=35
        )
        self.output_entry.pack(side="left", fill="x", expand=True, padx=(10, 5), pady=10)
        
        browse_btn = ctk.CTkButton(
            output_path_frame,
            text="Procurar",
            command=self._browse_output_path,
            width=100
        )
        browse_btn.pack(side="right", padx=(5, 10), pady=10)
        
        # Frame de controles
        controls_frame = ctk.CTkFrame(main_frame)
        controls_frame.pack(fill="x", padx=10, pady=5)
        
        # Botões
        self.download_btn = ctk.CTkButton(
            controls_frame,
            text="Baixar",
            command=self._start_download,
            height=40,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.download_btn.pack(side="left", padx=10, pady=10)
        
        self.cancel_btn = ctk.CTkButton(
            controls_frame,
            text="Cancelar",
            command=self._cancel_download,
            height=40,
            state="disabled"
        )
        self.cancel_btn.pack(side="left", padx=5, pady=10)
        
        self.clear_btn = ctk.CTkButton(
            controls_frame,
            text="Limpar",
            command=self._clear_form,
            height=40
        )
        self.clear_btn.pack(side="left", padx=5, pady=10)
        
        # Frame de progresso
        progress_frame = ctk.CTkFrame(main_frame)
        progress_frame.pack(fill="x", padx=10, pady=5)
        
        # Barra de progresso
        self.progress_var = ctk.DoubleVar()
        self.progress_bar = ctk.CTkProgressBar(
            progress_frame,
            variable=self.progress_var,
            height=20
        )
        self.progress_bar.pack(fill="x", padx=10, pady=(10, 5))
        
        # Label de status
        self.status_label = ctk.CTkLabel(
            progress_frame,
            text="Pronto para baixar",
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(pady=(0, 10))
        
        # Frame do histórico
        history_frame = ctk.CTkFrame(main_frame)
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Cria o frame de histórico
        self.history_widget = HistoryFrame(history_frame, self.controller)
        self.history_widget.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Atualiza as opções de qualidade
        self._update_quality_options()
    
    def _update_quality_options(self):
        """Atualiza as opções de qualidade no menu."""
        qualities = self.controller.get_available_qualities()
        values = [q[0] for q in qualities]
        labels = [q[1] for q in qualities]
        
        self.quality_menu.configure(values=values)
        
        # Atualiza o valor padrão
        default_quality = self.controller.get_config('download.default_quality', 'high_quality')
        if default_quality in values:
            self.quality_var.set(default_quality)
    
    def _update_output_filename(self, video_title: str = "video") -> None:
        """Updates the output filename with safe video title."""
        try:
            # Get YoutCatcher directory
            base_dir = self.controller.get_default_output_path()
            
            # Clean video title for safe filename
            safe_title = "".join(c for c in video_title if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_title = safe_title[:50]  # Limit length
            
            if not safe_title:
                safe_title = "video"
                
            # Add quality suffix
            quality = self.quality_var.get()
            extension = '.mp3' if quality == "audio_only" else '.mp4'
            
            # Create unique filename in YoutCatcher directory
            filename = f"{safe_title}{extension}"
            full_path = os.path.join(base_dir, filename)
            
            # Add counter if file exists
            counter = 1
            while os.path.exists(full_path):
                filename = f"{safe_title}_{counter}{extension}"
                full_path = os.path.join(base_dir, filename)
                counter += 1
                
            self.output_path_var.set(full_path)
            
        except Exception as e:
            self.logger.error(f"Error updating output filename: {str(e)}")
            # Set fallback path
            fallback_path = os.path.join(self.controller.get_default_output_path(), "video.mp4")
            self.output_path_var.set(fallback_path)
    
    def _on_quality_change(self, quality: str):
        """Evento de mudança de qualidade."""
        # Atualiza a extensão do arquivo baseada na qualidade
        output_path = self.output_path_var.get()
        if output_path and not output_path.endswith(('.mp4', '.mp3', '.webm')):
            if quality == "audio_only":
                if not output_path.endswith('.mp3'):
                    output_path += '.mp3'
            else:
                if not output_path.endswith('.mp4'):
                    output_path += '.mp4'
            
            self.output_path_var.set(output_path)
    
    def _browse_output_path(self):
        """Abre o diálogo para selecionar pasta de destino."""
        initial_dir = self.output_path_var.get()
        if not os.path.exists(initial_dir):
            initial_dir = os.path.expanduser("~")
        
        folder = filedialog.askdirectory(
            title="Selecionar pasta de destino",
            initialdir=initial_dir
        )
        
        if folder:
            # Adiciona o nome do arquivo baseado na qualidade
            quality = self.quality_var.get()
            if quality == "audio_only":
                filename = "video.mp3"
            else:
                filename = "video.mp4"
            
            full_path = os.path.join(folder, filename)
            self.output_path_var.set(full_path)
    
    def _start_download(self):
        """Inicia o download."""
        try:
            url = self.url_entry.get().strip()
            quality = self.quality_var.get()
            output_path = self.output_path_var.get().strip()
            
            # Validações básicas
            if not url:
                messagebox.showerror("Erro", "Por favor, insira uma URL do YouTube")
                return
            
            # Obtém informações do vídeo primeiro
            success, video_info, error = self.controller.get_video_info(url)
            if not success:
                messagebox.showerror("Erro", f"Erro ao obter informações do vídeo:\n{error}")
                return
            
            # Atualiza o nome do arquivo com o título do vídeo
            self._update_output_filename(video_info.title)
            output_path = self.output_path_var.get().strip()
            
            if not output_path:
                messagebox.showerror("Erro", "Por favor, selecione uma pasta de destino")
                return
            
            # Desabilita o botão de download
            self.download_btn.configure(state="disabled")
            self.cancel_btn.configure(state="normal")
            
            # Inicia o download em uma thread separada
            def download_thread():
                try:
                    success, error = self.controller.start_download(url, quality, output_path)
                    self.after(0, lambda: self._on_download_started(success, error))
                except Exception as e:
                    self.logger.error(f"Erro na thread de download: {str(e)}")
                    self.after(0, lambda: self._on_download_started(False, str(e)))
            
            threading.Thread(target=download_thread, daemon=True).start()
            
        except Exception as e:
            self.logger.error(f"Erro ao iniciar download: {str(e)}")
            messagebox.showerror("Erro", f"Erro ao iniciar download: {str(e)}")
            self.download_btn.configure(state="normal")
            self.cancel_btn.configure(state="disabled")
    
    def _on_download_started(self, success: bool, error: Optional[str]):
        """Callback quando o download é iniciado."""
        if not success:
            self.download_btn.configure(state="normal")
            self.cancel_btn.configure(state="disabled")
            self.progress_var.set(0)
            self.status_label.configure(text="Erro ao iniciar download")
            messagebox.showerror("Erro", f"Erro ao iniciar download:\n{error}")
        else:
            self.status_label.configure(text="Download iniciado...")
    
    def _cancel_download(self):
        """Cancela o download atual."""
        if self.controller.cancel_download():
            self.download_btn.configure(state="normal")
            self.cancel_btn.configure(state="disabled")
            self.progress_var.set(0)
            self.status_label.configure(text="Download cancelado")
            messagebox.showinfo("Cancelado", "Download cancelado pelo usuário")
    
    def _clear_form(self):
        """Limpa o formulário."""
        self.url_entry.delete(0, "end")
        self._update_output_filename()  # Reset do nome do arquivo
        self.progress_var.set(0)
        self.status_label.configure(text="Pronto para baixar")
    
    def _on_progress_update(self, progress: float):
        """Callback de atualização de progresso."""
        try:
            # Garante que o progresso está entre 0 e 100
            progress = max(0, min(100, progress))
            self.progress_var.set(progress / 100.0)
            
            # Atualiza o status com o progresso
            self.status_label.configure(text=f"Baixando... {progress:.1f}%")
        except Exception as e:
            self.logger.error(f"Erro ao atualizar progresso: {str(e)}")
    
    def _on_status_update(self, status: str):
        """Callback de atualização de status."""
        try:
            # Não atualiza o status se estiver mostrando progresso
            current_text = self.status_label.cget("text")
            if "Baixando..." not in current_text or "concluído" in status.lower() or "erro" in status.lower():
                self.status_label.configure(text=status)
        except Exception as e:
            self.logger.error(f"Erro ao atualizar status: {str(e)}")
    
    def _on_download_complete(self, result: DownloadResult):
        """Callback de download completo."""
        try:
            # Reabilita o botão de download
            self.download_btn.configure(state="normal")
            self.cancel_btn.configure(state="disabled")
            
            if result.success:
                self.progress_var.set(1.0)
                self.status_label.configure(text="Download concluído!")
                
                # Mostra mensagem de sucesso
                file_size_mb = result.file_size / (1024 * 1024) if result.file_size else 0
                messagebox.showinfo(
                    "Sucesso", 
                    f"Download concluído!\n\n"
                    f"Arquivo: {os.path.basename(result.file_path)}\n"
                    f"Tamanho: {file_size_mb:.1f} MB\n"
                    f"Duração: {result.download_duration:.1f}s"
                )
                
                # Atualiza o histórico
                try:
                    self.history_widget._load_history()
                except Exception as history_error:
                    self.logger.error(f"Erro ao atualizar histórico: {str(history_error)}")
                    
                # Limpa o formulário para próximo download
                self.url_entry.delete(0, "end")
            else:
                self.progress_var.set(0)
                self.status_label.configure(text=f"Erro: {result.error_message}")
                messagebox.showerror("Erro", f"Erro no download:\n{result.error_message}")
                
        except Exception as e:
            self.logger.error(f"Erro no callback de download completo: {str(e)}")
            # Garante que os botões sejam reabilitados mesmo em caso de erro
            try:
                self.download_btn.configure(state="normal")
                self.cancel_btn.configure(state="disabled")
                self.progress_var.set(0)
                self.status_label.configure(text="Erro no download")
            except:
                pass
    
    def _load_window_config(self):
        """Carrega a configuração da janela."""
        if self.controller.get_config('ui.remember_window_position', True):
            width = self.controller.get_config('ui.window_size.width', 800)
            height = self.controller.get_config('ui.window_size.height', 600)
            x = self.controller.get_config('ui.window_position.x', 300)
            y = self.controller.get_config('ui.window_position.y', 50)
            
            self.geometry(f"{width}x{height}+{x}+{y}")
    
    def _save_window_config(self):
        """Salva a configuração da janela."""
        if self.controller.get_config('ui.remember_window_position', True):
            geometry = self.geometry()
            # Formato: "widthxheight+x+y"
            parts = geometry.split('+')
            size_parts = parts[0].split('x')
            
            self.controller.set_config('ui.window_size.width', int(size_parts[0]))
            self.controller.set_config('ui.window_size.height', int(size_parts[1]))
            self.controller.set_config('ui.window_position.x', int(parts[1]))
            self.controller.set_config('ui.window_position.y', int(parts[2]))
    
    def _on_closing(self):
        """Evento de fechamento da janela."""
        self._save_window_config()
        self.controller.shutdown()
        self.destroy()
    
    def run(self):
        """Executa a aplicação."""
        self.logger.info("Iniciando interface gráfica")
        self.mainloop()
