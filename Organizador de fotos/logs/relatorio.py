import os

from datetime import datetime

from config import RELATORIO_NOME


class Relatorio:

    def __init__(self):

        self.processadas = 0

        self.duplicadas = []

        self.editadas = []

        self.revisar = []

        self.erros = []

    def salvar(self):

        os.makedirs(
            "logs",
            exist_ok=True
        )

        data = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        caminho = os.path.join(
            "logs",
            f"{data}_{RELATORIO_NOME}"
        )

        with open(
            caminho,
            "w",
            encoding="utf-8"
        ) as arquivo:

            arquivo.write(
                f"Processadas: {self.processadas}\n"
            )

            arquivo.write(
                f"Duplicadas: {len(self.duplicadas)}\n"
            )

            arquivo.write(
                f"Editadas: {len(self.editadas)}\n"
            )

            arquivo.write(
                f"Revisar: {len(self.revisar)}\n\n"
            )

        return caminho