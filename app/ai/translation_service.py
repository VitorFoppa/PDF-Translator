from pathlib import Path

from llama_cpp import Llama


class TranslationService:
    """Gerencia o modelo local e realiza traduções."""

    def __init__(self, caminho_modelo=None):
        """Inicializa o serviço de tradução."""

        raiz_projeto = Path(__file__).resolve().parents[2]

        if caminho_modelo is None:
            caminho_modelo = (
                raiz_projeto
                / "models"
                / "Qwen3-0.6B-Instruct-Q4_K_M.gguf"
            )

        self.caminho_modelo = Path(caminho_modelo)
        self.modelo = None

    def carregar_modelo(self):
        """Carrega o modelo GGUF na memória."""

        if not self.caminho_modelo.is_file():
            raise FileNotFoundError(
                f"Modelo não encontrado: {self.caminho_modelo}"
            )

        print("Carregando modelo de IA...")

        self.modelo = Llama(
            model_path=str(self.caminho_modelo),
            n_ctx=1024,
            n_threads=2,
            n_batch=128,
            use_mmap=True,
            use_mlock=False,
            verbose=False
        )

        print("Modelo carregado com sucesso!")

    def traduzir(
        self,
        texto,
        idioma_origem="Inglês",
        idioma_destino="Português"
    ):
        """Traduz um texto utilizando o modelo local."""

        if self.modelo is None:
            raise RuntimeError(
                "O modelo ainda não foi carregado."
            )

        texto = texto.strip()

        if not texto:
            return ""

        prompt = (
            "<|im_start|>system\n"
            "You are a professional English to Brazilian Portuguese translator. "
            "Translate faithfully and naturally. "
            "Preserve technical terminology and the original meaning. "
            "Do not summarize, explain or add information. "
            "Return only the translation.\n"
            "<|im_end|>\n"
            "<|im_start|>user\n"
            "Translate the following text into Brazilian Portuguese:\n"
            f"{texto}\n"
            "<|im_end|>\n"
            "<|im_start|>assistant\n"
            "<think>\n</think>\n"
        )

        resposta = self.modelo(
            prompt,
            temperature=0.1,
            max_tokens=256,
            stop=["<|im_end|>", "<|endoftext|>"]
        )

        traducao = resposta["choices"][0]["text"].strip()

        return traducao

    def descarregar_modelo(self):
        """Libera o modelo da memória."""

        if self.modelo is not None:
            del self.modelo
            self.modelo = None

            print("Modelo descarregado da memória.")