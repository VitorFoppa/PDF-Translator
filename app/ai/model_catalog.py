
from app.ai.model_manager import ModelManager


class ModelCatalog:
    """Mantém o catálogo de modelos disponíveis para download."""

    
    MODELOS = [
        {
            "id": "qwen3-0.6b-instruct-q4km",
            "nome": "Qwen3 0.6B Instruct Q4_K_M",
            "arquivo": "Qwen3-0.6B-Instruct-Q4_K_M.gguf",
            "descricao": "Modelo compacto para tarefas gerais e tradução.",
            "tamanho": "Aproximadamente 484 MB",
            "formato": "GGUF",
            "quantizacao": "Q4_K_M",
            "repositorio": "lm-kit/qwen-3-0.6b-instruct-gguf",
            "url": (
                "https://huggingface.co/lm-kit/"
                "qwen-3-0.6b-instruct-gguf/resolve/main/"
                "Qwen3-0.6B-Q4_K_M.gguf"
            ),
            "sha256": (
                "2b1a7ed56061ad1275847412f61e8e009"
                "ada37ef865dccc25747dcc76eea9811"
            ),
            "licenca": "Apache 2.0",
        },
        {
            "id": "qwen2.5-0.5b-instruct-q4km",
            "nome": "Qwen2.5 0.5B Instruct Q4_K_M",
            "arquivo": "qwen2.5-0.5b-instruct-q4_k_m.gguf",
            "descricao": (
                "Modelo compacto da família Qwen2.5, "
                "ajustado para seguir instruções."
            ),
            "tamanho": "Aproximadamente 491 MB",
            "formato": "GGUF",
            "quantizacao": "Q4_K_M",
            "repositorio": "Qwen/Qwen2.5-0.5B-Instruct-GGUF",
            "url": (
                "https://huggingface.co/Qwen/"
                "Qwen2.5-0.5B-Instruct-GGUF/resolve/main/"
                "qwen2.5-0.5b-instruct-q4_k_m.gguf"
            ),
            "sha256": (
                "74a4da8c9fdbcd15bd1f6d01d621410d"
                "31c6fc00986f5eb687824e7b93d7a9db"
            ),
            "licenca": "Apache 2.0",
        },
    ]


    def __init__(self):
        self.gerenciador = ModelManager()

    def listar_modelos(self):
        """Retorna os modelos do catálogo e informa quais já estão instalados."""

        modelos_instalados = {
            modelo["nome"]
            for modelo in self.gerenciador.listar_modelos()
        }

        catalogo = []

        for modelo in self.MODELOS:
            item = modelo.copy()
            item["instalado"] = (
                item["arquivo"] in modelos_instalados
            )
            catalogo.append(item)

        return catalogo

    def obter_modelo(self, identificador):
        """Localiza um modelo pelo identificador."""

        for modelo in self.MODELOS:
            if modelo["id"] == identificador:
                return modelo.copy()

        raise ValueError("Modelo não encontrado no catálogo.")
