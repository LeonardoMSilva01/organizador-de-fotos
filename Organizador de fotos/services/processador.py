import threading
import os

from config import EXTENSOES_VIDEO

from services.scanner import listar_fotos

from services.organizador import (
    Organizador
)

from services.classificador import (
    Classificador
)

from utils.hash_utils import (
    calcular_sha256,
    calcular_phash
)

from utils.exif_utils import (
    obter_data,
    extrair_metadados
)

from utils.relatorio import (
    Relatorio
)

from utils.cache_utils import (
    CacheDestino
)


class Processador:

    def __init__(
        self,
        origem,
        destino,
        callback_progresso,
        callback_status,
        callback_contadores
    ):

        self.origem = origem

        self.destino = destino

        self.callback_progresso = callback_progresso

        self.callback_status = callback_status

        self.callback_contadores = callback_contadores

        self.hashes = {}

        self.phashes = []

        self.hashes_destino = {}

        self.phashes_destino = []

        self.relatorio = Relatorio(destino)

        self.analisadas = 0

        self.videos = 0

        self.duplicadas = 0

        self.editadas = 0

        self.revisar = 0

    def iniciar(self):

        threading.Thread(
            target=self.executar,
            daemon=True
        ).start()

    def executar(self):

        self.callback_status("Carregando arquivos de origem...")

        arquivos = listar_fotos(
            self.origem
        )

        total = len(
            arquivos
        )

        if total == 0:
            self.callback_status("Nenhum arquivo encontrado na origem.")
            return

        self.callback_status("Carregando cache do destino...")
        cache = CacheDestino(self.destino)

        # Escaneia arquivos atualmente na pasta de destino
        arquivos_destino = listar_fotos(self.destino)
        cached_data = cache.obter_todos()
        arquivos_processados_no_destino = set()

        total_destino = len(arquivos_destino)
        for idx, arq_dest in enumerate(arquivos_destino, start=1):
            if idx % 100 == 0 or idx == total_destino:
                self.callback_status(f"Sincronizando cache: {idx}/{total_destino} arquivos no destino...")

            rel_path = os.path.relpath(arq_dest, self.destino).replace("\\", "/")
            arquivos_processados_no_destino.add(rel_path)

            try:
                tamanho = os.path.getsize(arq_dest)
                mtime = os.path.getmtime(arq_dest)

                # Se está no cache e os metadados batem, reaproveita os hashes
                if rel_path in cached_data and cached_data[rel_path][0] == tamanho and cached_data[rel_path][1] == mtime:
                    _, _, sha, phash = cached_data[rel_path]
                else:
                    # Caso contrário, recalcula e atualiza o banco
                    print(f"[DEBUG SYNC] Processando arquivo no destino: {arq_dest}", flush=True)
                    print(f"[DEBUG SYNC] Lendo SHA256...", flush=True)
                    sha = calcular_sha256(arq_dest)
                    print(f"[DEBUG SYNC] SHA256 lido: {sha}", flush=True)
                    print(f"[DEBUG SYNC] Lendo phash...", flush=True)
                    phash = calcular_phash(arq_dest)
                    print(f"[DEBUG SYNC] phash lido: {phash}", flush=True)
                    cache.inserir_ou_atualizar(rel_path, tamanho, mtime, sha, phash)

                self.hashes_destino[sha] = rel_path
                if phash:
                    self.phashes_destino.append(phash)

            except Exception as e:
                print(f"[DEBUG SYNC] Erro ao sincronizar {rel_path}: {e}", flush=True)
                self.relatorio.erros.append(f"Erro ao ler arquivo no destino {rel_path}: {str(e)}")

        # Remove do cache do banco os arquivos que foram deletados manualmente do destino
        for rel_path in cached_data:
            if rel_path not in arquivos_processados_no_destino:
                cache.remover_registro(rel_path)

        # Salva o estado do cache sincronizado no banco de dados
        cache.commit()

        # Inicia o processamento dos arquivos da origem
        for indice, arquivo in enumerate(
            arquivos,
            start=1
        ):

            try:

                self.processar(
                    arquivo,
                    cache
                )

                self.callback_progresso(
                    indice / total
                )

                self.callback_contadores(
                    self.analisadas,
                    self.videos,
                    self.duplicadas,
                    self.editadas,
                    self.revisar
                )

                # Commit periódico para não acumular muitas alterações em disco
                if indice % 100 == 0:
                    cache.commit()

            except Exception as erro:

                self.relatorio.erros.append(
                    f"Erro ao processar {os.path.basename(arquivo)}: {str(erro)}"
                )

        cache.fechar()

        relatorio = (
            self.relatorio.salvar()
        )

        self.callback_status(
            f"Concluído\n{relatorio}"
        )

    def processar(
        self,
        arquivo,
        cache
    ):

        self.callback_status(
            arquivo
        )

        print(f"[DEBUG] Processando arquivo de origem: {arquivo}", flush=True)

        # Verifica se o arquivo é um vídeo
        eh_video = arquivo.lower().endswith(EXTENSOES_VIDEO)

        print(f"[DEBUG] Calculando SHA256...", flush=True)
        sha = calcular_sha256(
            arquivo
        )
        print(f"[DEBUG] SHA256 calculado: {sha}", flush=True)

        # 1. Se o arquivo já existe na pasta de destino (de uma execução anterior e não foi processado neste lote)
        if sha in self.hashes_destino and sha not in self.hashes:
            print("[DEBUG] Arquivo duplicado já existente no destino. Pulando.", flush=True)
            self.duplicadas += 1
            self.relatorio.duplicadas.append(
                arquivo
            )
            self.analisadas += 1
            self.relatorio.processadas += 1
            return

        # --- FLUXO DE VÍDEO ---
        if eh_video:
            print("[DEBUG] Arquivo é um vídeo. Extraindo data de modificação...", flush=True)
            try:
                from datetime import datetime
                data = datetime.fromtimestamp(os.path.getmtime(arquivo))
            except Exception:
                from datetime import datetime
                data = datetime.now()

            pastas = Organizador.criar_pastas(self.destino, data)

            # 2b. Duplicado dentro do mesmo lote (vídeo)
            if sha in self.hashes:
                print("[DEBUG] Vídeo duplicado no mesmo lote. Copiando para 'Excluir'...", flush=True)
                caminho_copiado = Organizador.copiar(arquivo, pastas["excluir"])
                tamanho = os.path.getsize(caminho_copiado)
                mtime = os.path.getmtime(caminho_copiado)
                rel_path = os.path.relpath(caminho_copiado, self.destino).replace("\\", "/")
                print("[DEBUG] Atualizando cache no banco...", flush=True)
                cache.inserir_ou_atualizar(rel_path, tamanho, mtime, sha, None)
                self.hashes_destino[sha] = rel_path
                self.duplicadas += 1
                self.relatorio.duplicadas.append(arquivo)
                self.analisadas += 1
                self.relatorio.processadas += 1
                return

            # Vídeo novo: copiar para a pasta Videos
            print("[DEBUG] Copiando vídeo para pasta 'Videos'...", flush=True)
            caminho_copiado = Organizador.copiar(arquivo, pastas["videos"])
            print(f"[DEBUG] Vídeo copiado para: {caminho_copiado}", flush=True)
            tamanho = os.path.getsize(caminho_copiado)
            mtime = os.path.getmtime(caminho_copiado)
            rel_path = os.path.relpath(caminho_copiado, self.destino).replace("\\", "/")
            print("[DEBUG] Atualizando cache no banco...", flush=True)
            cache.inserir_ou_atualizar(rel_path, tamanho, mtime, sha, None)
            self.hashes_destino[sha] = rel_path
            self.hashes[sha] = arquivo
            self.videos += 1
            self.relatorio.videos.append(arquivo)
            self.analisadas += 1
            self.relatorio.processadas += 1
            return

        # --- FLUXO DE IMAGEM ---
        print("[DEBUG] Extraindo metadados e phash...", flush=True)
        # Obter os metadados abrindo o arquivo apenas uma vez
        data, phash = extrair_metadados(
            arquivo
        )
        print(f"[DEBUG] Metadados obtidos. Data: {data}, phash: {phash}", flush=True)

        pastas = (
            Organizador.criar_pastas(
                self.destino,
                data
            )
        )

        # 2. Se a foto é duplicada dentro deste mesmo lote da origem (ainda não copiada para o destino)
        if sha in self.hashes:
            print("[DEBUG] Foto duplicada no mesmo lote. Copiando para pasta 'Excluir'...", flush=True)
            caminho_copiado = Organizador.copiar(
                arquivo,
                pastas["excluir"]
            )
            print(f"[DEBUG] Foto copiada para: {caminho_copiado}", flush=True)

            # Salva no cache do banco de dados
            tamanho = os.path.getsize(caminho_copiado)
            mtime = os.path.getmtime(caminho_copiado)
            rel_path = os.path.relpath(caminho_copiado, self.destino).replace("\\", "/")
            print("[DEBUG] Atualizando cache no banco...", flush=True)
            cache.inserir_ou_atualizar(rel_path, tamanho, mtime, sha, None)
            self.hashes_destino[sha] = rel_path

            self.duplicadas += 1

            self.relatorio.duplicadas.append(
                arquivo
            )

            self.analisadas += 1
            self.relatorio.processadas += 1

            return

        # Classifica utilizando a lista de phashes de fotos do destino e deste lote
        todas_phashes = self.phashes_destino + self.phashes
        print("[DEBUG] Classificando imagem...", flush=True)
        classificacao = (
            Classificador.classificar(
                phash,
                todas_phashes
            )
        )
        print(f"[DEBUG] Classificação: {classificacao}", flush=True)

        if classificacao == "EDITADA":
            print("[DEBUG] Copiando para Editadas...", flush=True)
            caminho_copiado = Organizador.copiar(
                arquivo,
                pastas["editadas"]
            )
            print(f"[DEBUG] Foto copiada para: {caminho_copiado}", flush=True)

            # Salva no cache do banco de dados
            tamanho = os.path.getsize(caminho_copiado)
            mtime = os.path.getmtime(caminho_copiado)
            rel_path = os.path.relpath(caminho_copiado, self.destino).replace("\\", "/")
            print("[DEBUG] Atualizando cache no banco...", flush=True)
            cache.inserir_ou_atualizar(rel_path, tamanho, mtime, sha, phash)
            self.hashes_destino[sha] = rel_path

            self.editadas += 1

            self.relatorio.editadas.append(
                arquivo
            )

        elif classificacao == "REVISAR":
            print("[DEBUG] Copiando para Revisar...", flush=True)
            caminho_copiado = Organizador.copiar(
                arquivo,
                pastas["revisar"]
            )
            print(f"[DEBUG] Foto copiada para: {caminho_copiado}", flush=True)

            # Salva no cache do banco de dados
            tamanho = os.path.getsize(caminho_copiado)
            mtime = os.path.getmtime(caminho_copiado)
            rel_path = os.path.relpath(caminho_copiado, self.destino).replace("\\", "/")
            print("[DEBUG] Atualizando cache no banco...", flush=True)
            cache.inserir_ou_atualizar(rel_path, tamanho, mtime, sha, phash)
            self.hashes_destino[sha] = rel_path

            self.revisar += 1

            self.relatorio.revisar.append(
                arquivo
            )

        else:
            print("[DEBUG] Copiando para pasta principal...", flush=True)
            caminho_copiado = Organizador.copiar(
                arquivo,
                pastas["principal"]
            )
            print(f"[DEBUG] Foto copiada para: {caminho_copiado}", flush=True)

            # Salva no cache do banco de dados
            tamanho = os.path.getsize(caminho_copiado)
            mtime = os.path.getmtime(caminho_copiado)
            rel_path = os.path.relpath(caminho_copiado, self.destino).replace("\\", "/")
            print("[DEBUG] Atualizando cache no banco...", flush=True)
            cache.inserir_ou_atualizar(rel_path, tamanho, mtime, sha, phash)
            self.hashes_destino[sha] = rel_path

        self.hashes[
            sha
        ] = arquivo

        if phash:

            self.phashes.append(
                phash
            )

        self.analisadas += 1

        self.relatorio.processadas += 1