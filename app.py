import customtkinter as ctk
import threading
import queue
import os

from services.yt_dlp_service import YTDLPService
from services.multi_download_service import MultiDownloadService
from utils.paths import get_script_path
from ui.interface import InterfaceMixin


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class Baixador(InterfaceMixin):
    def __init__(self, janela):
        self.janela = janela
        self.janela.title("YT Downloader")
        self.janela.geometry("850x760")
        self.janela.minsize(750, 650)
        self.centralizar_janela(janela, 850, 760)

        self.fila = queue.Queue()
        self.pasta_destino = None
        self.itens = []
        self.consultando_titulo = False
        self.baixando_multiplo = False

        self.caminho = get_script_path()
        self.servico = YTDLPService(self.caminho)
        self.servico_multiplo = MultiDownloadService(self.servico, self.fila)

        self.criar_interface()
        self.janela.after(100, self.processar_fila)

    def centralizar_janela(self, janela, largura, altura):
        janela.update_idletasks()
        largura_tela = janela.winfo_screenwidth()
        altura_tela = janela.winfo_screenheight()
        x = (largura_tela - largura) // 2
        y = (altura_tela - altura) // 2
        janela.geometry(f"{largura}x{altura}+{x}+{y}")

    def verificar_script(self):
        if not os.path.isfile(self.caminho):
            self.status.configure(
                text="Arquivo yt.ps1 não encontrado!",
                text_color="#F87171"
            )
            return False
        return True

    def reiniciar_progresso(self):
        self.barra.set(0)
        self.porcentagem.configure(text="0%")
        self.info.configure(
            text="Velocidade: -- | Baixado: --/-- | ETA: --"
        )

    def iniciar_download(self):
        link = self.url.get().strip()
        opcao = self.formato.get()

        if not link:
            self.status.configure(
                text="Insira um link antes de continuar!",
                text_color="#F87171"
            )
            return

        if not self.verificar_script():
            return

        self.reiniciar_progresso()
        self.status.configure(text="Preparando download...", text_color="gray")
        self.botao.configure(state="disabled", text="BAIXANDO...")

        threading.Thread(
            target=self.executar_download,
            args=(link, opcao),
            daemon=True
        ).start()

    def executar_download(self, link, opcao):
        try:
            processo = self.servico.iniciar_download(link, opcao)

            for linha in processo.stdout:
                self.fila.put(("linha_individual", linha.strip()))

            self.fila.put(("fim_individual", processo.wait()))

        except Exception as erro:
            self.fila.put(("erro_individual", str(erro)))

    def adicionar_link(self):
        link = self.url_multipla.get().strip()

        if not link:
            self.status.configure(
                text="Cole um link antes de adicionar.",
                text_color="#F87171"
            )
            return

        if not self.verificar_script():
            return

        if self.consultando_titulo or self.baixando_multiplo:
            return

        if any(item["link"] == link for item in self.itens):
            self.status.configure(
                text="Esse vídeo já está na lista.",
                text_color="#FBBF24"
            )
            return

        self.consultando_titulo = True
        self.botao_adicionar.configure(state="disabled", text="CONSULTANDO...")
        self.status.configure(text="Consultando título do vídeo...", text_color="gray")

        threading.Thread(
            target=self.consultar_titulo,
            args=(link,),
            daemon=True
        ).start()

    def consultar_titulo(self, link):
        try:
            codigo, saida = self.servico.consultar_titulo(link)
            titulo = None

            for linha in saida.splitlines():
                if linha.startswith("TITULO|"):
                    titulo = linha.split("|", 1)[1].strip()
                    break

            if codigo == 0 and titulo:
                self.fila.put(("titulo_ok", (link, titulo)))
            else:
                self.fila.put(("titulo_erro", saida.strip()))

        except Exception as erro:
            self.fila.put(("titulo_erro", str(erro)))

    def adicionar_item_visual(self, link, titulo):
        self.texto_lista_vazia.pack_forget()

        item = {
            "link": link,
            "titulo": titulo,
            "formato": "2",
            "status": "Na fila"
        }

        quadro = ctk.CTkFrame(self.lista_visual)
        quadro.pack(fill="x", padx=3, pady=5)

        texto = ctk.CTkLabel(
            quadro,
            text=titulo,
            anchor="w",
            justify="left",
            wraplength=330
        )
        texto.pack(side="left", fill="x", expand=True, padx=10, pady=10)

        formato = ctk.CTkOptionMenu(
            quadro,
            values=["MP3", "MP4"],
            width=85,
            command=lambda valor, dados=item: dados.update(
                {"formato": "1" if valor == "MP3" else "2"}
            )
        )
        formato.set("MP4")
        formato.pack(side="left", padx=5)

        situacao = ctk.CTkLabel(
            quadro,
            text="Na fila",
            width=85,
            text_color="gray"
        )
        situacao.pack(side="left", padx=5)

        remover = ctk.CTkButton(
            quadro,
            text="X",
            width=32,
            fg_color="#9B2C2C",
            hover_color="#7F1D1D",
            command=lambda dados=item: self.remover_item(dados)
        )
        remover.pack(side="right", padx=8)

        item.update({
            "quadro": quadro,
            "situacao": situacao,
            "formato_menu": formato
        })
        self.itens.append(item)

        self.url_multipla.delete(0, "end")
        self.status.configure(
            text=f'"{titulo}" adicionado à lista.',
            text_color="#4ADE80"
        )

    def remover_item(self, item):
        if self.baixando_multiplo:
            return

        item["quadro"].destroy()
        self.itens.remove(item)

        if not self.itens:
            self.texto_lista_vazia.pack(pady=25)

    def iniciar_download_multiplo(self):
        if self.baixando_multiplo or self.consultando_titulo:
            return

        if not self.itens:
            self.status.configure(
                text="Adicione pelo menos um vídeo à lista.",
                text_color="#F87171"
            )
            return

        if not self.verificar_script():
            return

        # Copia os dados para que a sequência não dependa de alterações na tela.
        lista = [
            {
                "link": item["link"],
                "titulo": item["titulo"],
                "formato": item["formato"]
            }
            for item in self.itens
        ]

        self.baixando_multiplo = True
        self.botao_todos.configure(state="disabled", text="BAIXANDO...")
        self.botao_adicionar.configure(state="disabled")
        for item in self.itens:
            item["formato_menu"].configure(state="disabled")

        self.reiniciar_progresso()
        self.status.configure(text="Iniciando downloads da lista...", text_color="gray")

        threading.Thread(
            target=self.servico_multiplo.executar,
            args=(lista,),
            daemon=True
        ).start()

    def processar_fila(self):
        while not self.fila.empty():
            tipo, conteudo = self.fila.get()

            if tipo == "linha_individual":
                self.tratar_linha_individual(conteudo)

            elif tipo == "fim_individual":
                self.finalizar_download_individual(conteudo)

            elif tipo == "erro_individual":
                self.status.configure(
                    text=f"Erro: {conteudo}",
                    text_color="#F87171"
                )
                self.liberar_botao_individual()

            elif tipo == "titulo_ok":
                link, titulo = conteudo
                self.adicionar_item_visual(link, titulo)
                self.consultando_titulo = False
                self.botao_adicionar.configure(
                    state="normal",
                    text="ADICIONAR"
                )

            elif tipo == "titulo_erro":
                self.consultando_titulo = False
                self.botao_adicionar.configure(
                    state="normal",
                    text="ADICIONAR"
                )
                self.status.configure(
                    text="Não foi possível consultar esse vídeo. Confira o link.",
                    text_color="#F87171"
                )
                print(conteudo)

            elif tipo == "multiplo_inicio":
                indice, titulo = conteudo
                self.reiniciar_progresso()
                self.status.configure(
                    text=f"Baixando {indice + 1}: {titulo[:65]}",
                    text_color="gray"
                )
                self.atualizar_status_item(indice, "Baixando...", "#60A5FA")

            elif tipo == "linha_multipla":
                indice, linha = conteudo
                self.tratar_linha_multipla(indice, linha)

            elif tipo == "multiplo_item_fim":
                indice, codigo = conteudo
                if codigo == 0:
                    self.atualizar_status_item(indice, "Concluído", "#4ADE80")
                else:
                    self.atualizar_status_item(indice, "Falhou", "#F87171")

            elif tipo == "multiplo_fim":
                sucessos, falhas = conteudo
                self.baixando_multiplo = False
                self.botao_todos.configure(
                    state="normal",
                    text="BAIXAR TODOS"
                )
                self.botao_adicionar.configure(state="normal")
                for item in self.itens:
                    item["formato_menu"].configure(state="normal")

                self.barra.set(1 if falhas == 0 else 0)
                self.porcentagem.configure(text="Lista finalizada")
                self.status.configure(
                    text=f"Concluído: {sucessos} | Com erro: {falhas}",
                    text_color="#4ADE80" if falhas == 0 else "#FBBF24"
                )
                self.mostrar_popup(
                    "Lista finalizada",
                    f"Downloads concluídos: {sucessos}\nDownloads com erro: {falhas}",
                    sucesso=(falhas == 0)
                )

        self.janela.after(100, self.processar_fila)

    def tratar_progresso(self, linha):
        if not linha.startswith("PROGRESSO|"):
            return

        dados = linha.split("|")
        if len(dados) < 6:
            return

        try:
            porcentagem = float(dados[1].replace("%", "").strip())
        except ValueError:
            return

        self.barra.set(max(0, min(1, porcentagem / 100)))
        self.porcentagem.configure(text=f"{porcentagem:.1f}%")
        self.info.configure(
            text=(
                f"Velocidade: {dados[2].strip()} | "
                f"Baixado: {dados[3].strip()}/{dados[4].strip()} | "
                f"ETA: {dados[5].strip()}"
            )
        )

    def tratar_linha_individual(self, linha):
        self.tratar_progresso(linha)

        if linha == "BAIXANDO_AUDIO":
            self.status.configure(text="Baixando áudio...")
        elif linha == "BAIXANDO_VIDEO":
            self.status.configure(text="Baixando vídeo...")
        elif linha == "DOWNLOAD_CONCLUIDO":
            self.barra.set(1)
            self.porcentagem.configure(text="100%")
            self.status.configure(
                text="Download concluído com sucesso!",
                text_color="#4ADE80"
            )
            self.mostrar_popup(
                "Download concluído!",
                "Seu arquivo foi baixado com sucesso.",
                sucesso=True
            )
        elif linha == "DOWNLOAD_ERRO":
            self.status.configure(
                text="Ocorreu um erro no download.",
                text_color="#F87171"
            )
            self.mostrar_popup(
                "Erro no download!",
                "Não foi possível concluir o download.",
                sucesso=False
            )
        elif linha.startswith("PASTA_DESTINO|"):
            self.definir_pasta(linha)
        elif linha == "ERRO_YTDLP_NAO_ENCONTRADO":
            self.status.configure(
                text="yt-dlp não encontrado. Instale o programa.",
                text_color="#F87171"
            )
        elif linha == "ERRO_FFMPEG_NAO_ENCONTRADO":
            self.status.configure(
                text="FFmpeg não encontrado. Instale o programa.",
                text_color="#F87171"
            )
        elif linha and linha != "INICIANDO":
            self.status.configure(text=linha[:100])

    def tratar_linha_multipla(self, indice, linha):
        self.tratar_progresso(linha)

        if linha == "BAIXANDO_AUDIO":
            self.atualizar_status_item(indice, "Áudio...", "#60A5FA")
        elif linha == "BAIXANDO_VIDEO":
            self.atualizar_status_item(indice, "Vídeo...", "#60A5FA")
        elif linha == "DOWNLOAD_CONCLUIDO":
            self.barra.set(1)
            self.porcentagem.configure(text="100%")
        elif linha.startswith("PASTA_DESTINO|"):
            self.definir_pasta(linha)
        elif linha == "ERRO_YTDLP_NAO_ENCONTRADO":
            self.status.configure(
                text="yt-dlp não encontrado. Verifique a instalação.",
                text_color="#F87171"
            )
        elif linha == "ERRO_FFMPEG_NAO_ENCONTRADO":
            self.status.configure(
                text="FFmpeg não encontrado. Verifique a instalação.",
                text_color="#F87171"
            )

    def definir_pasta(self, linha):
        self.pasta_destino = linha.split("|", 1)[1]
        self.botao_pasta.configure(state="normal")

    def atualizar_status_item(self, indice, texto, cor):
        if 0 <= indice < len(self.itens):
            self.itens[indice]["situacao"].configure(
                text=texto,
                text_color=cor
            )

    def finalizar_download_individual(self, codigo):
        if codigo != 0:
            self.status.configure(
                text=f"Download encerrado com erro (código {codigo}).",
                text_color="#F87171"
            )
        self.liberar_botao_individual()

    def liberar_botao_individual(self):
        self.botao.configure(
            state="normal",
            text="INICIAR DOWNLOAD"
        )

    def mostrar_popup(self, titulo, mensagem, sucesso=True):
        popup = ctk.CTkToplevel(self.janela)
        popup.title(titulo)
        popup.geometry("350x220")
        popup.resizable(False, False)
        popup.transient(self.janela)
        popup.grab_set()

        if sucesso:
            icone, cor = "✓", "#4ADE80"
        else:
            icone, cor = "✕", "#F87171"

        ctk.CTkLabel(
            popup, text=icone,
            font=("Arial", 42, "bold"),
            text_color=cor
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            popup, text=titulo,
            font=("Arial", 20, "bold")
        ).pack(pady=5)

        ctk.CTkLabel(
            popup, text=mensagem,
            font=("Arial", 13),
            wraplength=300
        ).pack(pady=5)

        ctk.CTkButton(
            popup, text="OK", width=120,
            command=popup.destroy
        ).pack(pady=15)

        def posicionar_popup():
            popup.update_idletasks()
            self.janela.update_idletasks()
            x = self.janela.winfo_rootx() + (
                self.janela.winfo_width() - popup.winfo_width()
            ) // 2
            y = self.janela.winfo_rooty() + (
                self.janela.winfo_height() - popup.winfo_height()
            ) // 2
            popup.geometry(f"+{x}+{y}")
            popup.focus_force()

        popup.after(100, posicionar_popup)

    def abrir_pasta(self):
        if self.pasta_destino and os.path.isdir(self.pasta_destino):
            os.startfile(self.pasta_destino)
        else:
            self.status.configure(
                text="Pasta de destino não encontrada!",
                text_color="#F87171"
            )

