import customtkinter as ctk


class InterfaceMixin:
    """Métodos responsáveis por montar os componentes da interface."""

    def criar_interface(self):
        self.container = ctk.CTkFrame(self.janela, corner_radius=15)
        self.container.pack(fill="both", expand=True, padx=25, pady=25)

        ctk.CTkLabel(
            self.container,
            text="YT DOWNLOADER",
            font=("Arial", 28, "bold")
        ).pack(pady=(20, 4))

        ctk.CTkLabel(
            self.container,
            text="Baixe vídeos e músicas com facilidade",
            text_color="gray"
        ).pack(pady=(0, 15))

        self.abas = ctk.CTkTabview(self.container)
        self.abas.pack(fill="both", expand=True, padx=15, pady=5)

        self.aba_individual = self.abas.add("Individual")
        self.aba_multiplo = self.abas.add("Múltiplo")

        self.criar_aba_individual()
        self.criar_aba_multiplo()

        self.barra = ctk.CTkProgressBar(self.container, width=500, height=15)
        self.barra.pack(pady=(15, 4))
        self.barra.set(0)

        self.porcentagem = ctk.CTkLabel(self.container, text="0%")
        self.porcentagem.pack()

        self.info = ctk.CTkLabel(
            self.container,
            text="Velocidade: -- | Baixado: --/-- | ETA: --",
            text_color="gray"
        )
        self.info.pack(pady=5)

        self.status = ctk.CTkLabel(
            self.container,
            text="Aguardando link...",
            text_color="gray"
        )
        self.status.pack(pady=5)

        self.botao_pasta = ctk.CTkButton(
            self.container,
            text="ABRIR PASTA DE DOWNLOADS",
            width=220,
            height=35,
            fg_color="transparent",
            border_width=1,
            text_color=("gray10", "white"),
            command=self.abrir_pasta,
            state="disabled"
        )
        self.botao_pasta.pack(pady=(5, 15))

    def criar_aba_individual(self):
        ctk.CTkLabel(
            self.aba_individual,
            text="Cole o link do vídeo que deseja baixar"
        ).pack(pady=(30, 8))

        self.url = ctk.CTkEntry(
            self.aba_individual,
            placeholder_text="https://www.youtube.com/watch?v=...",
            width=500,
            height=40
        )
        self.url.pack(pady=8)

        self.formato = ctk.StringVar(value="2")
        opcoes = ctk.CTkFrame(self.aba_individual, fg_color="transparent")
        opcoes.pack(pady=12)

        ctk.CTkRadioButton(
            opcoes, text="Áudio MP3",
            variable=self.formato, value="1"
        ).pack(side="left", padx=20)

        ctk.CTkRadioButton(
            opcoes, text="Vídeo MP4",
            variable=self.formato, value="2"
        ).pack(side="left", padx=20)

        self.botao = ctk.CTkButton(
            self.aba_individual,
            text="INICIAR DOWNLOAD",
            width=220,
            height=42,
            font=("Arial", 14, "bold"),
            command=self.iniciar_download
        )
        self.botao.pack(pady=15)

    def criar_aba_multiplo(self):
        ctk.CTkLabel(
            self.aba_multiplo,
            text="Adicione os vídeos à sua lista"
        ).pack(pady=(12, 6))

        linha_url = ctk.CTkFrame(self.aba_multiplo, fg_color="transparent")
        linha_url.pack(fill="x", padx=15, pady=5)

        self.url_multipla = ctk.CTkEntry(
            linha_url,
            placeholder_text="Cole aqui o link do YouTube...",
            height=38
        )
        self.url_multipla.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.url_multipla.bind("<Return>", lambda evento: self.adicionar_link())

        self.botao_adicionar = ctk.CTkButton(
            linha_url,
            text="ADICIONAR",
            width=115,
            command=self.adicionar_link
        )
        self.botao_adicionar.pack(side="right")

        ctk.CTkLabel(
            self.aba_multiplo,
            text="Lista de downloads",
            font=("Arial", 15, "bold")
        ).pack(anchor="w", padx=18, pady=(12, 5))

        self.lista_visual = ctk.CTkScrollableFrame(
            self.aba_multiplo,
            height=270
        )
        self.lista_visual.pack(fill="both", expand=True, padx=15, pady=5)

        self.texto_lista_vazia = ctk.CTkLabel(
            self.lista_visual,
            text="Nenhum vídeo adicionado ainda.",
            text_color="gray"
        )
        self.texto_lista_vazia.pack(pady=25)

        self.botao_todos = ctk.CTkButton(
            self.aba_multiplo,
            text="BAIXAR TODOS",
            width=220,
            height=42,
            font=("Arial", 14, "bold"),
            command=self.iniciar_download_multiplo
        )
        self.botao_todos.pack(pady=15)

