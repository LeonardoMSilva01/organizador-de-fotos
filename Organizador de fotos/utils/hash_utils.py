import hashlib
import os

from PIL import Image

import imagehash


# Arquivos maiores que este limite (50 MB) usam hash rápido (parcial)
# para evitar travamento ao ler de mídias lentas como DVDs
TAMANHO_LIMITE_HASH = 50 * 1024 * 1024  # 50 MB


def calcular_hash_rapido(caminho, tamanho):
    """
    Hash parcial: combina tamanho + primeiros 512KB + últimos 512KB do arquivo.
    Muito mais rápido para arquivos grandes em mídias lentas (DVD, HDs lentos).
    Confiável o suficiente para detectar duplicatas em vídeos e arquivos grandes.
    """
    CHUNK = 512 * 1024  # 512 KB
    sha = hashlib.sha256()
    # Inclui o tamanho do arquivo no hash para diferenciar arquivos distintos do mesmo tamanho
    sha.update(str(tamanho).encode())
    try:
        with open(caminho, "rb") as f:
            # Lê o início do arquivo
            sha.update(f.read(CHUNK))
            # Lê o fim do arquivo (se o arquivo for grande o suficiente)
            if tamanho > CHUNK * 2:
                f.seek(-CHUNK, 2)
                sha.update(f.read(CHUNK))
    except Exception:
        pass
    return "QUICK:" + sha.hexdigest()


def calcular_sha256(caminho):
    tamanho = os.path.getsize(caminho)

    # Para arquivos grandes, usa hash rápido para não travar em mídias lentas
    if tamanho > TAMANHO_LIMITE_HASH:
        print(f"[DEBUG] Arquivo grande ({tamanho // (1024*1024)}MB) - usando hash rápido.", flush=True)
        return calcular_hash_rapido(caminho, tamanho)

    sha = hashlib.sha256()

    with open(caminho, "rb") as arquivo:

        while True:

            bloco = arquivo.read(65536)

            if not bloco:
                break

            sha.update(bloco)

    return sha.hexdigest()


def calcular_phash(caminho):

    try:

        with Image.open(caminho) as imagem:

            return str(
                imagehash.phash(
                    imagem
                )
            )

    except Exception:

        return None