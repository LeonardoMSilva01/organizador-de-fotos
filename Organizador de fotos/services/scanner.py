import os

from config import EXTENSOES_IMAGEM, EXTENSOES_VIDEO


def listar_fotos(pasta):

    arquivos = []

    for raiz, _, nomes in os.walk(pasta):

        for nome in nomes:

            nome_lower = nome.lower()
            if nome_lower.endswith(EXTENSOES_IMAGEM) or nome_lower.endswith(EXTENSOES_VIDEO):

                arquivos.append(
                    os.path.join(
                        raiz,
                        nome
                    )
                )

    return arquivos