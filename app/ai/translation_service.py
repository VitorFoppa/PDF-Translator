from llama_cpp import Llama

from app.ai.model_manager import ModelManager


class TranslationService:
    """Gerencia o modelo local e realiza traduções."""

    def __init__(self):
        self.gerenciador = ModelManager()
        self.caminho_modelo = None
        self.modelo = None

    def carregar_modelo(self):
        """Carrega o modelo atualmente selecionado."""

        self.caminho_modelo = (
            self.gerenciador.obter_modelo_ativo()
        )

        if self.caminho_modelo is None:
            raise FileNotFoundError(
                "Nenhum modelo GGUF foi encontrado. "
                "Instale ou selecione um modelo."
            )

        self.modelo = Llama(
            model_path=str(self.caminho_modelo),
            n_ctx=1024,
            n_threads=2,
            n_batch=128,
            use_mmap=True,
            use_mlock=False,
            verbose=False
        )

    def traduzir(
        self,
        texto,
        idioma_origem="English",
        idioma_destino="Brazilian Portuguese"
    ):
        """Traduz um texto utilizando o modelo carregado."""

        if self.modelo is None:
            raise RuntimeError(
                "O modelo de inteligência artificial não foi carregado."
            )

        prompt = (
            "<|im_start|>system\n"
            "You are a professional English to Brazilian Portuguese "
            "translator. "
            "Translate faithfully and naturally. "
            "Preserve technical terminology and the original meaning. "
            "Do not summarize, explain or add information. "
            "Return only the translation.\n"
            "<|im_end|>\n"
            "<|im_start|>user\n"
            f"Translate the following text from {idioma_origem} "
            f"into {idioma_destino}:\n"
            f"{texto}\n"
            "<|im_end|>\n"
            "<|im_start|>assistant\n"
            "<think>\n</think>\n"
        )

        resposta = self.modelo(
            prompt,
            temperature=0.1,
            max_tokens=512,
            stop=[
                "<|im_end|>",
                "<|endoftext|>"
            ]
        )

        traducao = resposta["choices"][0]["text"].strip()

        if not traducao:
            raise RuntimeError(
                "O modelo não retornou uma tradução."
            )

        return traducao

    def descarregar_modelo(self):
        """Libera os recursos utilizados pelo modelo."""

        if self.modelo is not None:
            del self.modelo
            self.modelo = None

        self.caminho_modelo = None