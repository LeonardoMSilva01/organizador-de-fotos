from PIL import Image
from PIL.ExifTags import TAGS

from datetime import datetime

import os
import imagehash


def obter_data(caminho):

    try:

        with Image.open(caminho) as img:

            exif = img.getexif()

            if exif:

                for tag_id, valor in exif.items():

                    nome_tag = TAGS.get(
                        tag_id,
                        tag_id
                    )

                    if nome_tag in (
                        "DateTimeOriginal",
                        "DateTime"
                    ):

                        return datetime.strptime(
                            valor,
                            "%Y:%m:%d %H:%M:%S"
                        )

    except Exception:

        pass

    try:

        return datetime.fromtimestamp(
            os.path.getmtime(
                caminho
            )
        )

    except Exception:

        return datetime.now()


def extrair_metadados(caminho):
    data = None
    phash = None
    try:
        with Image.open(caminho) as img:
            # 1. Extrair data EXIF
            try:
                exif = img.getexif()
                if exif:
                    for tag_id, valor in exif.items():
                        nome_tag = TAGS.get(tag_id, tag_id)
                        if nome_tag in ("DateTimeOriginal", "DateTime"):
                            data = datetime.strptime(valor, "%Y:%m:%d %H:%M:%S")
                            break
            except Exception:
                pass

            # 2. Calcular phash
            try:
                phash = str(imagehash.phash(img))
            except Exception:
                pass
    except Exception:
        pass

    # Fallback para a data se não foi encontrada no EXIF
    if not data:
        try:
            data = datetime.fromtimestamp(os.path.getmtime(caminho))
        except Exception:
            data = datetime.now()

    return data, phash