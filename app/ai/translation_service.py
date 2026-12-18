
from llama_cpp import Llama

from app.ai.model_manager import ModelManager


class TranslationService:
    """Gerencia o carregamento do modelo e a tradução de textos."""

    def __init__(self):
        self.gerenciador = ModelManager()
        self.caminho_modelo = None
        self.modelo = None

    def carregar_modelo(self):
        """Carrega o modelo GGUF selecionado no gerenciador."""

        self.caminho_modelo = self.gerenciador.obter_modelo_ativo()

        if self.caminho_modelo is None:
            raise FileNotFoundError(
                "Nenhum modelo de IA foi encontrado. "
                "Instale e selecione um modelo primeiro."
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

    def montar_prompt(self, texto, idioma_origem, idioma_destino):
        """Monta o prompt conforme a família do modelo selecionado."""

        prompt = (
            "<|im_start|>system\n"
            "You are a professional translator. "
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
        )

        # O Qwen3 utiliza o marcador para encerrar o bloco de raciocínio.
        # O Qwen2.5 não utiliza esse mecanismo.
        nome_modelo = self.caminho_modelo.name.lower()

        if "qwen3" in nome_modelo:
            prompt += "<think>\n</think>\n"

        return prompt

    def extrair_traducao(self, resposta):
        """Remove blocos de raciocínio e retorna somente a tradução."""

        traducao = resposta.strip()

        # O Qwen3 pode retornar o raciocínio antes da resposta final.
        if "</think>" in traducao:
            traducao = traducao.rsplit("</think>", 1)[1].strip()

        elif "<think>" in traducao:
            raise RuntimeError(
                "O modelo retornou um bloco de raciocínio "
                "sem apresentar uma resposta final."
            )

        if not traducao:
            raise RuntimeError(
                "O modelo não retornou uma tradução válida."
            )

        return traducao

    def traduzir(
        self,
        texto,
        idioma_origem="English",
        idioma_destino="Brazilian Portuguese"
    ):
        """Traduz um texto utilizando o modelo carregado."""

        if self.modelo is None:
            raise RuntimeError(
                "O modelo de IA não está carregado."
            )

        prompt = self.montar_prompt(
            texto,
            idioma_origem,
            idioma_destino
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

        texto_resposta = resposta["choices"][0]["text"]

        traducao = self.extrair_traducao(texto_resposta)

        return traducao

    def descarregar_modelo(self):
        """Libera os recursos utilizados pelo modelo."""

        if self.modelo is not None:
            del self.modelo
            self.modelo = None

        self.caminho_modelo = None
