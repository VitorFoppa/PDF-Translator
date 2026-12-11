
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread


class PDFRequestHandler(SimpleHTTPRequestHandler):
    """Entrega arquivos do PDF.js e PDFs com suporte a HTTP Range."""

    def do_GET(self):
        caminho_requisicao = self.path.split("?", 1)[0]

        if caminho_requisicao == "/document.pdf":
            self.enviar_documento()
            return

        super().do_GET()

    def do_HEAD(self):
        caminho_requisicao = self.path.split("?", 1)[0]

        if caminho_requisicao == "/document.pdf":
            self.enviar_documento(enviar_corpo=False)
            return

        super().do_HEAD()

    def enviar_documento(self, enviar_corpo=True):
        """Entrega o PDF inteiro ou somente o intervalo solicitado."""

        caminho = self.server.document_path

        if caminho is None or not caminho.is_file():
            self.send_error(404, "Documento não encontrado")
            return

        tamanho = caminho.stat().st_size
        cabecalho_range = self.headers.get("Range")

        inicio = 0
        fim = tamanho - 1
        status = 200

        if cabecalho_range:
            try:
                unidade, intervalo = cabecalho_range.split("=", 1)

                if unidade.strip().lower() != "bytes":
                    raise ValueError("Unidade de intervalo inválida")

                # Esta implementação atende intervalos únicos.
                if "," in intervalo:
                    raise ValueError("Intervalos múltiplos não suportados")

                parte_inicio, parte_fim = intervalo.split("-", 1)

                if parte_inicio == "":
                    # Exemplo: bytes=-500
                    sufixo = int(parte_fim)

                    if sufixo <= 0:
                        raise ValueError("Sufixo inválido")

                    inicio = max(0, tamanho - sufixo)
                    fim = tamanho - 1

                else:
                    inicio = int(parte_inicio)
                    fim = int(parte_fim) if parte_fim else tamanho - 1

                    if inicio >= tamanho or inicio < 0 or fim < inicio:
                        raise ValueError("Intervalo fora do documento")

                    fim = min(fim, tamanho - 1)

                status = 206

            except (ValueError, TypeError):
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{tamanho}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return

        comprimento = fim - inicio + 1

        self.send_response(status)
        self.send_header("Content-Type", "application/pdf")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(comprimento))
        self.send_header("Cache-Control", "no-cache")

        if status == 206:
            self.send_header(
                "Content-Range",
                f"bytes {inicio}-{fim}/{tamanho}"
            )

        self.end_headers()

        if not enviar_corpo:
            return

        try:
            with caminho.open("rb") as arquivo:
                arquivo.seek(inicio)

                restante = comprimento

                while restante > 0:
                    bloco = arquivo.read(min(1024 * 1024, restante))

                    if not bloco:
                        break

                    self.wfile.write(bloco)
                    restante -= len(bloco)

        except (BrokenPipeError, ConnectionResetError):
            # O visualizador pode cancelar uma requisição anterior.
            pass

    def log_message(self, format, *args):
        """Evita mensagens desnecessárias no terminal."""
        pass


class LocalPDFServer:
    """Servidor HTTP acessível somente pela máquina local."""

    def __init__(self, diretorio):
        self.diretorio = Path(diretorio).resolve()
        self.servidor = None
        self.thread = None

    def iniciar(self):
        """Inicia o servidor em uma porta local disponível."""

        manipulador = partial(
            PDFRequestHandler,
            directory=str(self.diretorio)
        )

        self.servidor = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            manipulador
        )

        self.servidor.daemon_threads = True
        self.servidor.document_path = None

        self.thread = Thread(
            target=self.servidor.serve_forever,
            daemon=True
        )

        self.thread.start()

        return self.url_base

    @property
    def url_base(self):
        """Retorna o endereço local do servidor."""

        if self.servidor is None:
            return None

        host, porta = self.servidor.server_address
        return f"http://{host}:{porta}"

    def definir_documento(self, caminho):
        """Define o PDF que será disponibilizado."""

        self.servidor.document_path = Path(caminho).resolve()

    def encerrar(self):
        """Encerra o servidor local."""

        if self.servidor is not None:
            self.servidor.shutdown()
            self.servidor.server_close()
            self.servidor = None
