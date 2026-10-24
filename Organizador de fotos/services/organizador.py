import os
import shutil

from config import MESES


class Organizador:

    @staticmethod
    def criar_pastas(
        destino_base,
        data_foto
    ):

        ano = str(
            data_foto.year
        )

        mes = MESES[
            data_foto.month
        ]

        principal = os.path.join(
            destino_base,
            ano,
            mes
        )

        excluir = os.path.join(
            principal,
            "Excluir"
        )

        editadas = os.path.join(
            principal,
            "Editadas"
        )

        revisar = os.path.join(
            principal,
            "Revisar"
        )

        videos = os.path.join(
            principal,
            "Videos"
        )

        os.makedirs(
            principal,
            exist_ok=True
        )

        os.makedirs(
            excluir,
            exist_ok=True
        )

        os.makedirs(
            editadas,
            exist_ok=True
        )

        os.makedirs(
            revisar,
            exist_ok=True
        )

        os.makedirs(
            videos,
            exist_ok=True
        )

        return {
            "principal": principal,
            "excluir": excluir,
            "editadas": editadas,
            "revisar": revisar,
            "videos": videos
        }

    @staticmethod
    def copiar(
        origem,
        destino
    ):

        nome = os.path.basename(
            origem
        )

        base, ext = os.path.splitext(
            nome
        )

        caminho = os.path.join(
            destino,
            nome
        )

        contador = 1

        while os.path.exists(
            caminho
        ):

            caminho = os.path.join(
                destino,
                f"{base}_{contador}{ext}"
            )

            contador += 1

        shutil.copy2(
            origem,
            caminho
        )

        return caminho