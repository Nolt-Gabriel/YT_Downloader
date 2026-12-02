import subprocess


class YTDLPService:
    """Centraliza a comunicação com o script PowerShell e o yt-dlp."""

    def __init__(self, caminho_script):
        self.caminho_script = caminho_script

    def _comando_base(self):
        return [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy", "Bypass",
            "-File", self.caminho_script
        ]

    def _executar(self, argumentos, capturar_saida=False):
        return subprocess.Popen(
            self._comando_base() + argumentos,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            creationflags=subprocess.CREATE_NO_WINDOW
        )

    def iniciar_download(self, link, formato):
        """Inicia um download e devolve o processo para leitura do progresso."""
        return self._executar([
            "-link", link,
            "-opcao", formato
        ])

    def consultar_titulo(self, link):
        """Consulta o título e devolve (código de saída, texto retornado)."""
        processo = self._executar([
            "-link", link,
            "-acao", "titulo"
        ])
        saida, _ = processo.communicate()
        return processo.returncode, saida
