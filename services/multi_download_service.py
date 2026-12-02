class MultiDownloadService:
    """Executa uma lista de downloads em sequência, fora da thread da interface."""

    def __init__(self, servico_download, fila):
        self.servico_download = servico_download
        self.fila = fila

    def executar(self, lista):
        sucessos = 0
        falhas = 0

        for indice, item in enumerate(lista):
            self.fila.put(("multiplo_inicio", (indice, item["titulo"])))

            try:
                processo = self.servico_download.iniciar_download(
                    item["link"],
                    item["formato"]
                )

                for linha in processo.stdout:
                    self.fila.put(("linha_multipla", (indice, linha.strip())))

                codigo = processo.wait()

            except Exception as erro:
                self.fila.put(("linha_multipla", (indice, f"Erro: {erro}")))
                codigo = 1

            self.fila.put(("multiplo_item_fim", (indice, codigo)))

            if codigo == 0:
                sucessos += 1
            else:
                falhas += 1

        self.fila.put(("multiplo_fim", (sucessos, falhas)))
