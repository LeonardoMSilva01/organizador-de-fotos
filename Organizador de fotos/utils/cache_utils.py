import sqlite3
import os

class CacheDestino:
    def __init__(self, destino_base):
        self.destino_base = os.path.abspath(destino_base)
        os.makedirs(self.destino_base, exist_ok=True)
        self.caminho_db = os.path.join(self.destino_base, ".organizador_cache.db")
        self.conn = None
        self.cursor = None
        self.conectar()
        self.criar_tabela()

    def conectar(self):
        self.conn = sqlite3.connect(self.caminho_db)
        self.cursor = self.conn.cursor()
        try:
            self.cursor.execute("PRAGMA journal_mode = WAL")
            self.cursor.execute("PRAGMA synchronous = NORMAL")
            self.cursor.execute("PRAGMA cache_size = -2000")
        except sqlite3.Error:
            pass

    def criar_tabela(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS cache_fotos (
                caminho_relativo TEXT PRIMARY KEY,
                tamanho INTEGER,
                mtime REAL,
                sha256 TEXT,
                phash TEXT
            )
        """)
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_sha256 ON cache_fotos (sha256)")
        self.conn.commit()

    def obter_todos(self):
        self.cursor.execute("SELECT caminho_relativo, tamanho, mtime, sha256, phash FROM cache_fotos")
        linhas = self.cursor.fetchall()
        # Retorna dicionário: caminho_relativo -> (tamanho, mtime, sha256, phash)
        return {r[0]: (r[1], r[2], r[3], r[4]) for r in linhas}

    def inserir_ou_atualizar(self, caminho_relativo, tamanho, mtime, sha256, phash):
        caminho_relativo = caminho_relativo.replace("\\", "/")
        self.cursor.execute("""
            INSERT OR REPLACE INTO cache_fotos (caminho_relativo, tamanho, mtime, sha256, phash)
            VALUES (?, ?, ?, ?, ?)
        """, (caminho_relativo, tamanho, mtime, sha256, phash))

    def remover_registro(self, caminho_relativo):
        caminho_relativo = caminho_relativo.replace("\\", "/")
        self.cursor.execute("DELETE FROM cache_fotos WHERE caminho_relativo = ?", (caminho_relativo,))

    def commit(self):
        if self.conn:
            self.conn.commit()

    def fechar(self):
        if self.conn:
            try:
                self.conn.commit()
            except Exception:
                pass
            self.conn.close()
