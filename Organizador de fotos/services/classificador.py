import imagehash

from config import (
    PHASH_EDITADA,
    PHASH_REVISAR
)


class Classificador:

    @staticmethod
    def distancia_phash(
        phash1,
        phash2
    ):

        try:

            h1 = imagehash.hex_to_hash(
                phash1
            )

            h2 = imagehash.hex_to_hash(
                phash2
            )

            return h1 - h2

        except Exception:

            return 999

    @classmethod
    def classificar(
        cls,
        phash_atual,
        lista_phash
    ):

        for phash_existente in lista_phash:

            distancia = cls.distancia_phash(
                phash_atual,
                phash_existente
            )

            if distancia <= PHASH_EDITADA:

                return "EDITADA"

            if distancia <= PHASH_REVISAR:

                return "REVISAR"

        return "NORMAL"