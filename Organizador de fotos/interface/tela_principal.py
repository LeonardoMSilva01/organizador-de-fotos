import customtkinter as ctk
from tkinter import filedialog
import os
from services.processador import Processador

# Configurações globais de aparência
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class Tela:
    def __init__(self):
        self.app = ctk.CTk()
        self.app.geometry("950x650")
        self.app.title("Organizador de Fotos Inteligente")
        self.app.resizable(False, False)
        
        self.criar_componentes()

    def criar_componentes(self):
        # Painel Principal com Espaçamento
        self.container = ctk.CTkFrame(self.app, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=30, pady=25)

        # Cabeçalho
        self.header_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.header_frame.pack(fill="x", pady=(0, 20))
        
        self.titulo = ctk.CTkLabel(
            self.header_frame,
            text="Organizador de Fotos",
            font=ctk.CTkFont(family="Outfit", size=32, weight="bold"),
            text_color="#ffffff"
        )
        self.titulo.pack(anchor="w")

        self.subtitulo = ctk.CTkLabel(
            self.header_frame,
            text="Organize suas imagens e vídeos por ano e mês, identifique duplicadas e agrupe edições automaticamente.",
            font=ctk.CTkFont(family="Inter", size=14),
            text_color="#8a8a8f"
        )
        self.subtitulo.pack(anchor="w", pady=(2, 0))

        # Seleção de Pastas (Card Central)
        self.setup_frame = ctk.CTkFrame(self.container, fg_color="#1c1c1e", corner_radius=12, border_width=1, border_color="#2c2c2e")
        self.setup_frame.pack(fill="x", pady=(0, 20), ipady=15)

        # Origem
        self.lbl_origem = ctk.CTkLabel(
            self.setup_frame,
            text="Pasta de Origem (Onde estão suas fotos bagunçadas):",
            font=ctk.CTkFont(family="Inter", size=13, weight="bold"),
            text_color="#eaeaea"
        )
        self.lbl_origem.pack(anchor="w", padx=20, pady=(15, 5))

        self.origem_container = ctk.CTkFrame(self.setup_frame, fg_color="transparent")
        self.origem_container.pack(fill="x", padx=20)

        self.origem = ctk.CTkEntry(
            self.origem_container,
            placeholder_text="Selecione a pasta de origem...",
            height=40,
            fg_color="#2c2c2e",
            border_color="#3a3a3c",
            text_color="#ffffff",
            font=ctk.CTkFont(family="Inter", size=13)
        )
        self.origem.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.btn_origem = ctk.CTkButton(
            self.origem_container,
            text="Buscar",
            width=100,
            height=40,
            font=ctk.CTkFont(family="Inter", size=13, weight="bold"),
            fg_color="#0a84ff",
            hover_color="#0066cc",
            command=self.escolher_origem
        )
        self.btn_origem.pack(side="right")

        # Destino
        self.lbl_destino = ctk.CTkLabel(
            self.setup_frame,
            text="Pasta de Destino (Onde a estrutura organizada será criada):",
            font=ctk.CTkFont(family="Inter", size=13, weight="bold"),
            text_color="#eaeaea"
        )
        self.lbl_destino.pack(anchor="w", padx=20, pady=(15, 5))

        self.destino_container = ctk.CTkFrame(self.setup_frame, fg_color="transparent")
        self.destino_container.pack(fill="x", padx=20)

        self.destino = ctk.CTkEntry(
            self.destino_container,
            placeholder_text="Selecione a pasta de destino...",
            height=40,
            fg_color="#2c2c2e",
            border_color="#3a3a3c",
            text_color="#ffffff",
            font=ctk.CTkFont(family="Inter", size=13)
        )
        self.destino.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.btn_destino = ctk.CTkButton(
            self.destino_container,
            text="Buscar",
            width=100,
            height=40,
            font=ctk.CTkFont(family="Inter", size=13, weight="bold"),
            fg_color="#0a84ff",
            hover_color="#0066cc",
            command=self.escolher_destino
        )
        self.btn_destino.pack(side="right")

        # Seção de Cards Informativos (Contadores)
        self.cards_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.cards_frame.pack(fill="x", pady=(0, 20))
        self.cards_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1, uniform="equal")

        # Card 1: Analisadas
        self.card_analisadas = self.criar_card(self.cards_frame, 0, "Analisadas", "0", "#0a84ff")
        self.lbl_analisadas_num = self.card_analisadas["num_label"]

        # Card 2: Vídeos
        self.card_videos = self.criar_card(self.cards_frame, 1, "Vídeos", "0", "#bf5af2")
        self.lbl_videos_num = self.card_videos["num_label"]

        # Card 3: Duplicadas
        self.card_duplicadas = self.criar_card(self.cards_frame, 2, "Duplicadas", "0", "#ff453a")
        self.lbl_duplicadas_num = self.card_duplicadas["num_label"]

        # Card 4: Editadas
        self.card_editadas = self.criar_card(self.cards_frame, 3, "Editadas", "0", "#30d158")
        self.lbl_editadas_num = self.card_editadas["num_label"]

        # Card 5: Revisar
        self.card_revisar = self.criar_card(self.cards_frame, 4, "Para Revisar", "0", "#ffd60a")
        self.lbl_revisar_num = self.card_revisar["num_label"]

        # Controle e Progresso
        self.controle_frame = ctk.CTkFrame(self.container, fg_color="#1c1c1e", corner_radius=12, border_width=1, border_color="#2c2c2e")
        self.controle_frame.pack(fill="both", expand=True)

        self.btn_iniciar = ctk.CTkButton(
            self.controle_frame,
            text="Iniciar Organização",
            height=45,
            font=ctk.CTkFont(family="Inter", size=15, weight="bold"),
            fg_color="#30d158",
            hover_color="#248a3d",
            command=self.iniciar
        )
        self.btn_iniciar.pack(fill="x", padx=20, pady=(20, 15))

        self.barra = ctk.CTkProgressBar(
            self.controle_frame,
            height=8,
            progress_color="#0a84ff",
            fg_color="#2c2c2e"
        )
        self.barra.pack(fill="x", padx=20, pady=(0, 15))
        self.barra.set(0)

        self.status = ctk.CTkLabel(
            self.controle_frame,
            text="Aguardando início...",
            font=ctk.CTkFont(family="Inter", size=12, slant="italic"),
            text_color="#8a8a8f",
            justify="center"
        )
        self.status.pack(fill="both", expand=True, padx=20, pady=(0, 15))

    def criar_card(self, parent, col, titulo, valor_inicial, cor_destaque):
        card = ctk.CTkFrame(parent, fg_color="#1c1c1e", corner_radius=12, border_width=1, border_color="#2c2c2e")
        card.grid(row=0, column=col, padx=(0 if col == 0 else 10, 0), sticky="ew")
        
        lbl_titulo = ctk.CTkLabel(
            card,
            text=titulo.upper(),
            font=ctk.CTkFont(family="Inter", size=11, weight="bold"),
            text_color="#8a8a8f"
        )
        lbl_titulo.pack(anchor="w", padx=15, pady=(15, 2))

        lbl_valor = ctk.CTkLabel(
            card,
            text=valor_inicial,
            font=ctk.CTkFont(family="Outfit", size=32, weight="bold"),
            text_color=cor_destaque
        )
        lbl_valor.pack(anchor="w", padx=15, pady=(0, 15))

        return {"frame": card, "num_label": lbl_valor}

    def escolher_origem(self):
        pasta = filedialog.askdirectory()
        if pasta:
            self.origem.delete(0, "end")
            self.origem.insert(0, pasta)

    def escolher_destino(self):
        pasta = filedialog.askdirectory()
        if pasta:
            self.destino.delete(0, "end")
            self.destino.insert(0, pasta)

    def atualizar_progresso(self, valor):
        self.app.after(0, lambda: self.barra.set(valor))

    def atualizar_status(self, texto):
        # Limita o tamanho do caminho da foto no status para não quebrar o layout
        if len(texto) > 90:
            texto = "..." + texto[-87:]
        self.app.after(0, lambda: self.status.configure(text=texto, font=ctk.CTkFont(family="Inter", size=13)))

    def atualizar_contadores(self, analisadas, videos, duplicadas, editadas, revisar):
        self.app.after(0, lambda: self.lbl_analisadas_num.configure(text=str(analisadas)))
        self.app.after(0, lambda: self.lbl_videos_num.configure(text=str(videos)))
        self.app.after(0, lambda: self.lbl_duplicadas_num.configure(text=str(duplicadas)))
        self.app.after(0, lambda: self.lbl_editadas_num.configure(text=str(editadas)))
        self.app.after(0, lambda: self.lbl_revisar_num.configure(text=str(revisar)))

    def iniciar(self):
        origem_dir = self.origem.get()
        destino_dir = self.destino.get()

        if not origem_dir or not os.path.exists(origem_dir):
            self.status.configure(text="Erro: Pasta de origem inválida ou vazia!", text_color="#ff453a")
            return
        
        if not destino_dir:
            self.status.configure(text="Erro: Selecione uma pasta de destino!", text_color="#ff453a")
            return

        # Limpa contadores e barra de progresso antes de iniciar
        self.atualizar_contadores(0, 0, 0, 0, 0)
        self.barra.set(0)
        self.btn_iniciar.configure(state="disabled")

        def reset_btn_after_completion():
            self.btn_iniciar.configure(state="normal")

        # Modifica o callback_status original para também habilitar o botão de iniciar ao terminar
        original_status_callback = self.atualizar_status
        def status_callback_wrapper(texto):
            original_status_callback(texto)
            if "Concluído" in texto:
                self.app.after(0, reset_btn_after_completion)

        Processador(
            origem_dir,
            destino_dir,
            self.atualizar_progresso,
            status_callback_wrapper,
            self.atualizar_contadores
        ).iniciar()

    def executar(self):
        self.app.mainloop()