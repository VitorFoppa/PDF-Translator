
import hashlib
import threading
import urllib.request
from pathlib import Path

from PySide6.QtCore import QThread, Signal


class ModelDownloadWorker(QThread):
    """Realiza o download e validação de um modelo GGUF."""

    progresso = Signal(int, int)
    download_concluido = Signal(str)
    erro_ocorrido = Signal(str)

    def __init__(self, modelo, diretorio_destino, parent=None):
        super().__init__(parent)

        self.modelo = modelo
        self.diretorio_destino = Path(diretorio_destino)
        self.cancelamento = threading.Event()

    def cancelar(self):
        """Solicita o cancelamento do download."""

        self.cancelamento.set()

    def run(self):
        """Executa o download e valida o arquivo."""

        arquivo_temporario = None

        try:
            nome_arquivo = self.modelo["arquivo"]

            if Path(nome_arquivo).name != nome_arquivo:
                raise ValueError("Nome de arquivo inválido.")

            url = self.modelo["url"]

            if not url.startswith("https://"):
                raise ValueError("A URL do modelo deve utilizar HTTPS.")

            caminho_final = self.diretorio_destino / nome_arquivo
            arquivo_temporario = caminho_final.with_name(
                caminho_final.name + ".part"
            )

            self.diretorio_destino.mkdir(
                parents=True,
                exist_ok=True,
            )

            if caminho_final.exists():
                raise FileExistsError(
                    "Este modelo já existe na pasta de modelos."
                )

            requisicao = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "PDF-Translator/1.0",
                },
            )

            hash_sha256 = hashlib.sha256()
            tamanho_baixado = 0

            with urllib.request.urlopen(
                requisicao,
                timeout=30,
            ) as resposta:

                tamanho_total = int(
                    resposta.headers.get("Content-Length", 0)
                )

                with arquivo_temporario.open("wb") as arquivo:
                    while True:
                        if self.cancelamento.is_set():
                            raise InterruptedError(
                                "Download cancelado pelo usuário."
                            )

                        bloco = resposta.read(1024 * 1024)

                        if not bloco:
                            break

                        arquivo.write(bloco)
                        hash_sha256.update(bloco)

                        tamanho_baixado += len(bloco)

                        self.progresso.emit(
                            tamanho_baixado,
                            tamanho_total,
                        )

            if tamanho_total > 0 and tamanho_baixado != tamanho_total:
                raise RuntimeError(
                    "O download terminou com tamanho diferente "
                    "do esperado."
                )

            hash_calculado = hash_sha256.hexdigest()
            hash_esperado = self.modelo["sha256"].lower()

            if hash_calculado != hash_esperado:
                raise RuntimeError(
                    "Falha na validação SHA-256. "
                    "O arquivo baixado não corresponde ao modelo original."
                )

            if self.cancelamento.is_set():
                raise InterruptedError("Download cancelado.")

            arquivo_temporario.replace(caminho_final)

            self.download_concluido.emit(str(caminho_final))

        except Exception as erro:
            if arquivo_temporario and arquivo_temporario.exists():
                try:
                    arquivo_temporario.unlink()
                except OSError:
                    pass

            self.erro_ocorrido.emit(str(erro))
