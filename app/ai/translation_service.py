
import re

from llama_cpp import Llama

from app.ai.model_manager import ModelManager


class TranslationService:
    """Gerencia o carregamento do modelo e a tradução de textos."""

    LIMITE_TOKENS_ENTRADA = 300
    MAX_TOKENS_SAIDA = 512
    LIMITE_REDIVISOES = 8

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

        nome_modelo = self.caminho_modelo.name.lower()

        if "qwen3" in nome_modelo:
            prompt += "<think>\n</think>\n"

        return prompt

    def extrair_traducao(self, resposta):
        """Extrai e valida a tradução retornada pelo modelo."""

        traducao = resposta.strip()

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

        padroes_introducao = [
            r"^Aqui está a tradução[^\n]*:\s*",
            r"^Segue a tradução[^\n]*:\s*",
            r"^Tradução:\s*",
        ]

        for padrao in padroes_introducao:
            traducao = re.sub(
                padrao,
                "",
                traducao,
                count=1,
                flags=re.IGNORECASE
            )

        traducao = traducao.strip()

        if not traducao:
            raise RuntimeError(
                "O modelo retornou somente uma introdução."
            )

        paragrafos = [
            p.strip()
            for p in re.split(r"\n\s*\n", traducao)
            if p.strip()
        ]

        for anterior, atual in zip(paragrafos, paragrafos[1:]):
            if " ".join(anterior.split()).casefold() == (
                " ".join(atual.split()).casefold()
            ):
                raise RuntimeError(
                    "A tradução repetiu um parágrafo inteiro."
                )

        frases = re.split(r"(?<=[.!?])\s+", traducao)
        ocorrencias = {}

        for frase in frases:
            normalizada = " ".join(
                re.findall(r"\w+", frase.casefold())
            )

            if len(normalizada.split()) < 8:
                continue

            ocorrencias[normalizada] = (
                ocorrencias.get(normalizada, 0) + 1
            )

            if ocorrencias[normalizada] >= 3:
                raise RuntimeError(
                    "O modelo entrou em um ciclo de repetição."
                )

        return traducao

    def contar_tokens(self, texto):
        """Conta os tokens de entrada."""

        return len(
            self.modelo.tokenize(
                texto.encode("utf-8"),
                add_bos=False
            )
        )

    def dividir_texto(self, texto):
        """Divide o texto em blocos de até 300 tokens."""

        palavras = re.findall(r"\S+\s*", texto)
        blocos = []
        bloco_atual = ""

        for palavra in palavras:
            candidato = bloco_atual + palavra

            if (
                self.contar_tokens(candidato)
                > self.LIMITE_TOKENS_ENTRADA
                and bloco_atual
            ):
                blocos.append(bloco_atual.strip())
                bloco_atual = palavra
            else:
                bloco_atual = candidato

        if bloco_atual.strip():
            blocos.append(bloco_atual.strip())

        return blocos

    def traduzir_bloco(
        self,
        texto,
        idioma_origem,
        idioma_destino
    ):
        """Traduz um bloco e subdivide automaticamente se necessário."""

        return self._traduzir_com_redivisao(
            texto,
            idioma_origem,
            idioma_destino,
            nivel=0
        )

    def _traduzir_com_redivisao(
        self,
        texto,
        idioma_origem,
        idioma_destino,
        nivel
    ):
        """Tenta traduzir; se houver truncamento, subdivide o bloco."""

        prompt = self.montar_prompt(
            texto,
            idioma_origem,
            idioma_destino
        )

        resposta = self.modelo(
            prompt,
            temperature=0.1,
            max_tokens=self.MAX_TOKENS_SAIDA,
            stop=[
                "<|im_end|>",
                "<|endoftext|>"
            ]
        )

        if not isinstance(resposta, dict):
            raise RuntimeError(
                "O modelo retornou uma resposta inválida."
            )

        escolhas = resposta.get("choices")

        if (
            not isinstance(escolhas, list)
            or not escolhas
            or not isinstance(escolhas[0], dict)
        ):
            raise RuntimeError(
                "O modelo retornou uma resposta inválida."
            )

        escolha = escolhas[0]
        texto_resposta = escolha.get("text", "")

        if escolha.get("finish_reason") == "length":
            if nivel >= self.LIMITE_REDIVISOES:
                raise RuntimeError(
                    "Não foi possível concluir a tradução de um "
                    "trecho mesmo após várias subdivisões."
                )

            partes = self._dividir_em_duas_partes(texto)

            if len(partes) != 2:
                raise RuntimeError(
                    "Não foi possível subdividir o trecho interrompido."
                )

            traducoes = []

            for parte in partes:
                traducoes.append(
                    self._traduzir_com_redivisao(
                        parte,
                        idioma_origem,
                        idioma_destino,
                        nivel + 1
                    )
                )

            return " ".join(traducoes)

        if not isinstance(texto_resposta, str) or not texto_resposta.strip():
            raise RuntimeError(
                "O modelo retornou uma resposta vazia."
            )

        return self.extrair_traducao(texto_resposta)

    def _dividir_em_duas_partes(self, texto):
        """Divide um trecho aproximadamente ao meio, preferindo espaços."""

        palavras = re.findall(r"\S+\s*", texto)

        if len(palavras) < 2:
            return []

        meio = len(palavras) // 2

        primeira = "".join(palavras[:meio]).strip()
        segunda = "".join(palavras[meio:]).strip()

        if not primeira or not segunda:
            return []

        return [primeira, segunda]

    def traduzir(
        self,
        texto,
        idioma_origem="English",
        idioma_destino="Brazilian Portuguese"
    ):
        """Traduz o texto completo sequencialmente em blocos."""

        if self.modelo is None:
            raise RuntimeError(
                "O modelo de IA não está carregado."
            )

        texto = texto.strip()

        if not texto:
            raise ValueError("O texto para tradução está vazio.")

        blocos = self.dividir_texto(texto)
        traducoes = []

        for indice, bloco in enumerate(blocos, start=1):
            traducao = self.traduzir_bloco(
                bloco,
                idioma_origem,
                idioma_destino
            )

            if not traducao:
                raise RuntimeError(
                    f"O bloco {indice} não retornou uma tradução."
                )

            traducoes.append(traducao)

        if len(traducoes) != len(blocos):
            raise RuntimeError(
                "A tradução não foi concluída para todos os blocos."
            )

        return "\n\n".join(traducoes)

    def descarregar_modelo(self):
        """Libera os recursos utilizados pelo modelo."""

        if self.modelo is not None:
            del self.modelo
            self.modelo = None

        self.caminho_modelo = None
