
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
                / "Qwen3-0.6B-Q4_K_M.gguf"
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

        mensagens = [
            {
                "role": "system",
                "content": (
                    "You are a professional English to Brazilian Portuguese translator. "
                    "Translate faithfully and naturally. "
                    "Preserve technical terminology and the original meaning. "
                    "Do not summarize, explain or add information. "
                    "Return only the translation.\n\n"

                    "You specialize in agricultural and agronomic documents. "
                    "Use the following terminology when appropriate:\n"
                    "- lime (in soil correction): calcário\n"
                    "- lime application rate: dose de aplicação de calcário\n"
                    "- liming: calagem\n"
                    "- soil acidity: acidez do solo\n"
                    "- base saturation: saturação por bases\n"
                    "- cation exchange capacity: capacidade de troca catiônica\n"
                    "- soybean crop: cultura da soja\n\n"

                    "Never leave these technical terms in English "
                    "when the listed Portuguese equivalent applies."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Translate the following text from "
                    f"{idioma_origem} into Brazilian Portuguese:\n\n"
                    f"{texto} /no_think"
                )
            }
        ]

        resposta = self.modelo.create_chat_completion(
            messages=mensagens,
            temperature=0.1,
            max_tokens=256
        )

        traducao = (
            resposta["choices"][0]["message"]["content"]
        )

        traducao = traducao.replace("<think>", "")
        traducao = traducao.replace("</think>", "")

        return traducao.strip()


    def descarregar_modelo(self):
        """Libera o modelo da memória."""

        if self.modelo is not None:
            del self.modelo
            self.modelo = None

            print("Modelo descarregado da memória.")
