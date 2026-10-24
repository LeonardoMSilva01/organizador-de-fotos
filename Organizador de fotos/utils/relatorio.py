import os
from config import RELATORIO_NOME

class Relatorio:
    def __init__(self, destino=""):
        self.destino = destino
        self.processadas = 0
        self.duplicadas = []
        self.editadas = []
        self.revisar = []
        self.videos = []
        self.erros = []

    def salvar(self):
        conteudo = []
        conteudo.append("=== RELATÓRIO DE ORGANIZAÇÃO ===")
        conteudo.append(f"Total de arquivos processados: {self.processadas}")
        conteudo.append(f"Vídeos organizados: {len(self.videos)}")
        conteudo.append(f"Duplicadas (excluídas): {len(self.duplicadas)}")
        conteudo.append(f"Editadas: {len(self.editadas)}")
        conteudo.append(f"Para revisar: {len(self.revisar)}")
        conteudo.append(f"Erros encontrados: {len(self.erros)}")
        conteudo.append("")

        if self.videos:
            conteudo.append("--- VÍDEOS ORGANIZADOS ---")
            for video in self.videos:
                conteudo.append(video)
            conteudo.append("")

        if self.duplicadas:
            conteudo.append("--- FOTOS DUPLICADAS ---")
            for foto in self.duplicadas:
                conteudo.append(foto)
            conteudo.append("")

        if self.editadas:
            conteudo.append("--- FOTOS EDITADAS ---")
            for foto in self.editadas:
                conteudo.append(foto)
            conteudo.append("")

        if self.revisar:
            conteudo.append("--- FOTOS PARA REVISAR ---")
            for foto in self.revisar:
                conteudo.append(foto)
            conteudo.append("")

        if self.erros:
            conteudo.append("--- ERROS ENCONTRADOS ---")
            for erro in self.erros:
                conteudo.append(erro)
            conteudo.append("")

        texto_relatorio = "\n".join(conteudo)

        if self.destino:
            caminho_arquivo = os.path.join(self.destino, RELATORIO_NOME)
            try:
                with open(caminho_arquivo, "w", encoding="utf-8") as f:
                    f.write(texto_relatorio)
            except Exception as e:
                self.erros.append(f"Erro ao salvar arquivo de relatório: {str(e)}")

        resumo = (
            f"Processadas: {self.processadas} | "
            f"Vídeos: {len(self.videos)} | "
            f"Duplicadas: {len(self.duplicadas)} | "
            f"Editadas: {len(self.editadas)} | "
            f"Revisar: {len(self.revisar)} | "
            f"Erros: {len(self.erros)}"
        )
        return resumo
