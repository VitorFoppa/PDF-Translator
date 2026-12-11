import json
from pathlib import Path

from PySide6.QtCore import QStandardPaths


class ModelManager:
    """Gerencia os modelos GGUF instalados no computador."""

    def __init__(self):
        # Diretório de modelos durante o desenvolvimento.
        self.diretorio_modelos = (
            Path(__file__).resolve().parents[2] / "models"
        )

        self.diretorio_modelos.mkdir(
            parents=True,
            exist_ok=True
        )

        # Diretório de configurações do usuário.
        diretorio_configuracao = Path(
            QStandardPaths.writableLocation(
                QStandardPaths.StandardLocation.AppConfigLocation
            )
        )

        diretorio_configuracao.mkdir(
            parents=True,
            exist_ok=True
        )

        self.arquivo_configuracao = (
            diretorio_configuracao / "config.json"
        )

    def carregar_configuracao(self):
        """Lê as configurações salvas pelo usuário."""

        if not self.arquivo_configuracao.is_file():
            return {}

        try:
            with self.arquivo_configuracao.open(
                "r",
                encoding="utf-8"
            ) as arquivo:
                configuracao = json.load(arquivo)

            if not isinstance(configuracao, dict):
                return {}

            return configuracao

        except (OSError, json.JSONDecodeError):
            return {}

    def salvar_configuracao(self, configuracao):
        """Salva as configurações em formato JSON."""

        arquivo_temporario = self.arquivo_configuracao.with_suffix(
            ".tmp"
        )

        with arquivo_temporario.open(
            "w",
            encoding="utf-8"
        ) as arquivo:
            json.dump(
                configuracao,
                arquivo,
                indent=4,
                ensure_ascii=False
            )

        arquivo_temporario.replace(
            self.arquivo_configuracao
        )

    def listar_modelos(self):
        """Retorna os modelos GGUF encontrados no computador."""

        modelos = []

        modelo_ativo = self.obter_modelo_ativo()

        for arquivo in sorted(
            self.diretorio_modelos.glob("*.gguf")
        ):
            if not arquivo.is_file():
                continue

            tamanho_bytes = arquivo.stat().st_size
            tamanho_mb = tamanho_bytes / (1024 * 1024)

            modelos.append({
                "nome": arquivo.name,
                "caminho": arquivo,
                "tamanho_bytes": tamanho_bytes,
                "tamanho_mb": round(tamanho_mb, 2),
                "ativo": (
                    modelo_ativo is not None
                    and arquivo.resolve() == modelo_ativo.resolve()
                )
            })

        return modelos

    def obter_modelo_ativo(self):
        """Retorna o caminho do modelo atualmente selecionado."""

        configuracao = self.carregar_configuracao()

        nome_modelo = configuracao.get("modelo_ativo")

        if nome_modelo:
            caminho = self.diretorio_modelos / nome_modelo

            if (
                caminho.is_file()
                and caminho.suffix.lower() == ".gguf"
                and caminho.parent.resolve()
                == self.diretorio_modelos.resolve()
            ):
                return caminho

        # Preferência inicial pelo modelo Instruct já testado.
        modelos_preferidos = [
            "Qwen3-0.6B-Instruct-Q4_K_M.gguf",
            "Qwen3-0.6B-Q4_K_M.gguf"
        ]

        for nome in modelos_preferidos:
            caminho = self.diretorio_modelos / nome

            if caminho.is_file():
                return caminho

        return None

    def ativar_modelo(self, nome_modelo):
        """Define qual modelo será utilizado nas próximas traduções."""

        if Path(nome_modelo).name != nome_modelo:
            raise ValueError("Nome de modelo inválido.")

        caminho = self.diretorio_modelos / nome_modelo

        if not caminho.is_file():
            raise FileNotFoundError(
                f"Modelo não encontrado: {nome_modelo}"
            )

        if caminho.suffix.lower() != ".gguf":
            raise ValueError(
                "Somente modelos no formato GGUF são aceitos."
            )

        configuracao = self.carregar_configuracao()
        configuracao["modelo_ativo"] = nome_modelo

        self.salvar_configuracao(configuracao)

    def remover_modelo(self, nome_modelo):
        """Remove um modelo instalado que não esteja ativo."""

        if Path(nome_modelo).name != nome_modelo:
            raise ValueError("Nome de modelo inválido.")

        caminho = self.diretorio_modelos / nome_modelo

        if not caminho.is_file():
            raise FileNotFoundError(
                f"Modelo não encontrado: {nome_modelo}"
            )

        if caminho.suffix.lower() != ".gguf":
            raise ValueError(
                "Somente arquivos GGUF podem ser removidos."
            )

        modelo_ativo = self.obter_modelo_ativo()

        if (
            modelo_ativo is not None
            and caminho.resolve() == modelo_ativo.resolve()
        ):
            raise ValueError(
                "Não é possível remover o modelo ativo. "
                "Ative outro modelo primeiro."
            )

        caminho.unlink()