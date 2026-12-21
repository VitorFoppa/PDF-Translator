
import json
import shutil
from pathlib import Path

from PySide6.QtCore import QStandardPaths

from app.paths import caminho_recurso


class ModelManager:
    """Gerencia os modelos GGUF instalados no computador."""

    # Modelo antigo sem Instruct: preservar no disco, mas não utilizar.
    MODELOS_NAO_SUPORTADOS = {
        "Qwen3-0.6B-Q4_K_M.gguf",
    }

    # Ordem de preferência para a primeira inicialização.
    MODELOS_PREFERIDOS = [
        "Qwen3-0.6B-Instruct-Q4_K_M.gguf",
        "qwen2.5-0.5b-instruct-q4_k_m.gguf",
    ]

    def __init__(self):
        # Diretório permanente dos modelos do usuário.
        self.diretorio_modelos = (
            Path.home()
            / ".local"
            / "share"
            / "pdf-translator"
            / "models"
        )

        self.diretorio_modelos.mkdir(
            parents=True,
            exist_ok=True
        )

        # Diretório permanente das configurações.
        diretorio_configuracao = (
            Path.home()
            / ".config"
            / "pdf-translator"
        )

        diretorio_configuracao.mkdir(
            parents=True,
            exist_ok=True
        )

        self.arquivo_configuracao = (
            diretorio_configuracao / "config.json"
        )

        # Migra os dados antigos sem remover os arquivos originais.
        self.migrar_modelos_antigos()
        self.migrar_configuracao_antiga()

    def migrar_modelos_antigos(self):
        """Copia modelos da pasta do projeto para a pasta do usuário."""

        diretorio_antigo = caminho_recurso("models")

        if not diretorio_antigo.is_dir():
            return

        for origem in diretorio_antigo.glob("*.gguf"):
            if not origem.is_file():
                continue

            if origem.name in self.MODELOS_NAO_SUPORTADOS:
                continue

            destino = self.diretorio_modelos / origem.name

        for origem in diretorio_antigo.glob("*.gguf"):
            if not origem.is_file():
                continue

            destino = self.diretorio_modelos / origem.name

            # Não sobrescreve arquivos que já foram migrados.
            if destino.exists():
                continue

            shutil.copy2(origem, destino)

    def migrar_configuracao_antiga(self):
        """Preserva a configuração anterior, se ela existir."""

        if self.arquivo_configuracao.exists():
            return

        localizacao_antiga = QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.AppConfigLocation
        )

        if not localizacao_antiga:
            return

        diretorio_antigo = Path(localizacao_antiga)
        arquivo_antigo = diretorio_antigo / "config.json"

        if not arquivo_antigo.is_file():
            return

        shutil.copy2(
            arquivo_antigo,
            self.arquivo_configuracao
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

        self.arquivo_configuracao.parent.mkdir(
            parents=True,
            exist_ok=True
        )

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
        """Retorna os modelos GGUF suportados encontrados."""

        modelos = []
        modelo_ativo = self.obter_modelo_ativo()

        for arquivo in sorted(
            self.diretorio_modelos.glob("*.gguf")
        ):
            if not arquivo.is_file():
                continue

            if arquivo.name in self.MODELOS_NAO_SUPORTADOS:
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

        if (
            isinstance(nome_modelo, str)
            and nome_modelo not in self.MODELOS_NAO_SUPORTADOS
            and Path(nome_modelo).name == nome_modelo
        ):
            caminho = self.diretorio_modelos / nome_modelo

            if (
                caminho.is_file()
                and caminho.suffix.lower() == ".gguf"
                and caminho.parent.resolve()
                == self.diretorio_modelos.resolve()
            ):
                return caminho

        # Seleciona um modelo Instruct conhecido se ainda não houver
        # uma seleção válida salva na configuração.
        for nome in self.MODELOS_PREFERIDOS:
            caminho = self.diretorio_modelos / nome

            if caminho.is_file():
                return caminho

        return None

    def ativar_modelo(self, nome_modelo):
        """Define qual modelo será utilizado nas próximas traduções."""

        if Path(nome_modelo).name != nome_modelo:
            raise ValueError("Nome de modelo inválido.")

        if nome_modelo in self.MODELOS_NAO_SUPORTADOS:
            raise ValueError(
                "Este modelo não é suportado para tradução. "
                "Utilize uma versão Instruct."
            )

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

        if nome_modelo in self.MODELOS_NAO_SUPORTADOS:
            raise ValueError(
                "Este modelo legado não pode ser removido "
                "pelo gerenciador."
            )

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
