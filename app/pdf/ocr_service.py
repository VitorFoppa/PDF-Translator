
import csv
import io
import re
import shutil
import subprocess
import tempfile

from pathlib import Path


class OCRServiceError(Exception):
    """Representa erros durante a extração ou reconhecimento de texto."""


class OCRService:
    """Extrai texto de PDFs e utiliza OCR quando necessário."""

    def __init__(
        self,
        idiomas="por+eng",
        resolucao=200,
        timeout_extracao=30,
        timeout_ocr=90,
    ):
        self.idiomas = idiomas
        self.resolucao = resolucao
        self.timeout_extracao = timeout_extracao
        self.timeout_ocr = timeout_ocr

        self.pdftotext = shutil.which("pdftotext")
        self.pdftoppm = shutil.which("pdftoppm")
        self.pdfimages = shutil.which("pdfimages")
        self.pdfinfo = shutil.which("pdfinfo")
        self.tesseract = shutil.which("tesseract")

    def _validar_arquivo(self, caminho_pdf):
        """Verifica se o PDF existe e se é um arquivo válido."""

        caminho = Path(caminho_pdf).expanduser().resolve()

        if not caminho.exists():
            raise OCRServiceError(
                f"Arquivo PDF não encontrado: {caminho}"
            )

        if not caminho.is_file():
            raise OCRServiceError(
                f"O caminho informado não é um arquivo: {caminho}"
            )

        if caminho.suffix.lower() != ".pdf":
            raise OCRServiceError(
                "O arquivo informado não possui extensão PDF."
            )

        return caminho

    def _validar_pagina(self, numero_pagina):
        """Valida o número da página informado."""

        if isinstance(numero_pagina, bool) or not isinstance(
            numero_pagina, int
        ):
            raise OCRServiceError(
                "O número da página deve ser um número inteiro."
            )

        if numero_pagina < 1:
            raise OCRServiceError(
                "O número da página deve ser maior ou igual a 1."
            )

    def _executar_comando(self, comando, timeout, ferramenta):
        """Executa uma ferramenta externa e trata possíveis falhas."""

        try:
            resultado = subprocess.run(
                comando,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                check=False,
            )

        except subprocess.TimeoutExpired as erro:
            raise OCRServiceError(
                f"Tempo limite excedido durante {ferramenta}."
            ) from erro

        except OSError as erro:
            raise OCRServiceError(
                f"Não foi possível executar {ferramenta}: {erro}"
            ) from erro

        if resultado.returncode != 0:
            detalhe = resultado.stderr.strip()

            raise OCRServiceError(
                f"Falha durante {ferramenta}: "
                f"{detalhe or 'erro desconhecido'}"
            )

        return resultado.stdout

    def _verificar_dependencia(self, caminho, nome):
        """Verifica se uma ferramenta externa está disponível."""

        if not caminho:
            raise OCRServiceError(
                f"A ferramenta {nome} não está instalada ou "
                "não foi encontrada no PATH."
            )

        return caminho

    def _obter_total_paginas(self, caminho_pdf):
        """Obtém a quantidade de páginas do documento."""

        ferramenta = self._verificar_dependencia(
            self.pdfinfo,
            "pdfinfo (pacote poppler-utils)",
        )

        resultado = self._executar_comando(
            [ferramenta, str(caminho_pdf)],
            timeout=self.timeout_extracao,
            ferramenta="leitura das informações do PDF",
        )

        correspondencia = re.search(
            r"^Pages:\s+(\d+)\s*$",
            resultado,
            re.MULTILINE,
        )

        if not correspondencia:
            raise OCRServiceError(
                "Não foi possível identificar a quantidade "
                "de páginas do PDF."
            )

        return int(correspondencia.group(1))

    def _validar_pagina_documento(self, caminho_pdf, numero_pagina):
        """Verifica se a página existe no documento."""

        total_paginas = self._obter_total_paginas(caminho_pdf)

        if numero_pagina > total_paginas:
            raise OCRServiceError(
                f"A página {numero_pagina} não existe. "
                f"O documento possui {total_paginas} página(s)."
            )

    def extrair_texto_nativo(self, caminho_pdf, numero_pagina):
        """Extrai o texto existente na camada textual do PDF."""

        caminho = self._validar_arquivo(caminho_pdf)
        self._validar_pagina(numero_pagina)

        ferramenta = self._verificar_dependencia(
            self.pdftotext,
            "pdftotext (pacote poppler-utils)",
        )

        self._validar_pagina_documento(caminho, numero_pagina)

        texto = self._executar_comando(
            [
                ferramenta,
                "-f",
                str(numero_pagina),
                "-l",
                str(numero_pagina),
                "-layout",
                "-enc",
                "UTF-8",
                str(caminho),
                "-",
            ],
            timeout=self.timeout_extracao,
            ferramenta="extração de texto nativo",
        )

        return texto.strip()

    def _extrair_imagens(self, caminho_pdf, numero_pagina, diretorio):
        """Extrai as imagens originais de uma página do PDF."""

        ferramenta = self._verificar_dependencia(
            self.pdfimages,
            "pdfimages (pacote poppler-utils)",
        )

        prefixo = Path(diretorio) / "pagina"

        self._executar_comando(
            [
                ferramenta,
                "-f",
                str(numero_pagina),
                "-l",
                str(numero_pagina),
                "-all",
                "-p",
                str(caminho_pdf),
                str(prefixo),
            ],
            timeout=self.timeout_ocr,
            ferramenta="extração das imagens do PDF",
        )

        return sorted(
            arquivo
            for arquivo in Path(diretorio).glob(
                f"pagina-{numero_pagina:03d}-*"
            )
            if arquivo.is_file()
        )

    def _executar_tesseract(self, caminho_imagem):
        """Reconhece o texto de uma imagem."""

        ferramenta = self._verificar_dependencia(
            self.tesseract,
            "tesseract-ocr",
        )

        return self._executar_comando(
            [
                ferramenta,
                str(caminho_imagem),
                "stdout",
                "-l",
                self.idiomas,
                "--psm",
                "3",
            ],
            timeout=self.timeout_ocr,
            ferramenta="reconhecimento OCR",
        ).strip()

    def _executar_tesseract_tsv(self, caminho_imagem):
        """Retorna texto, palavras, linhas e parágrafos reconhecidos."""

        ferramenta = self._verificar_dependencia(
            self.tesseract,
            "tesseract-ocr",
        )

        resultado = self._executar_comando(
            [
                ferramenta,
                str(caminho_imagem),
                "stdout",
                "-l",
                self.idiomas,
                "--psm",
                "3",
                "tsv",
            ],
            timeout=self.timeout_ocr,
            ferramenta="reconhecimento OCR com coordenadas",
        )

        leitor = csv.DictReader(
            io.StringIO(resultado),
            delimiter="\t",
        )

        palavras = []
        largura = 0
        altura = 0

        for linha in leitor:
            nivel = int(linha["level"])

            if nivel == 1:
                largura = int(linha["width"])
                altura = int(linha["height"])

            if nivel != 5:
                continue

            texto = linha["text"].strip()

            if not texto:
                continue

            palavras.append({
                "texto": texto,
                "x": int(linha["left"]),
                "y": int(linha["top"]),
                "largura": int(linha["width"]),
                "altura": int(linha["height"]),
                "confianca": float(linha["conf"]),
                "bloco": int(linha["block_num"]),
                "paragrafo": int(linha["par_num"]),
                "linha": int(linha["line_num"]),
                "palavra": int(linha["word_num"]),
            })

        grupos_paragrafos = {}

        for palavra in palavras:
            chave = (
                palavra["bloco"],
                palavra["paragrafo"],
            )

            grupos_paragrafos.setdefault(chave, {})
            grupos_paragrafos[chave].setdefault(
                palavra["linha"],
                [],
            )
            grupos_paragrafos[chave][palavra["linha"]].append(
                palavra
            )

        paragrafos = []
        todas_linhas = []

        for (bloco, numero_paragrafo), grupos_linhas in (
            grupos_paragrafos.items()
        ):
            linhas_paragrafo = []

            for numero_linha, palavras_linha in grupos_linhas.items():
                palavras_linha.sort(
                    key=lambda palavra: palavra["palavra"]
                )

                x_min = min(p["x"] for p in palavras_linha)
                y_min = min(p["y"] for p in palavras_linha)
                x_max = max(
                    p["x"] + p["largura"] for p in palavras_linha
                )
                y_max = max(
                    p["y"] + p["altura"] for p in palavras_linha
                )

                linha = {
                    "texto": " ".join(
                        p["texto"] for p in palavras_linha
                    ),
                    "bloco": bloco,
                    "paragrafo": numero_paragrafo,
                    "linha": numero_linha,
                    "x": x_min,
                    "y": y_min,
                    "largura": x_max - x_min,
                    "altura": y_max - y_min,
                    "palavras": palavras_linha,
                }

                linhas_paragrafo.append(linha)
                todas_linhas.append(linha)

            texto_paragrafo = "\n".join(
                linha["texto"] for linha in linhas_paragrafo
            )

            paragrafos.append({
                "texto": texto_paragrafo,
                "bloco": bloco,
                "paragrafo": numero_paragrafo,
                "linhas": linhas_paragrafo,
            })

        texto = "\n\n".join(
            paragrafo["texto"] for paragrafo in paragrafos
        )

        return {
            "texto": texto,
            "largura_imagem": largura,
            "altura_imagem": altura,
            "palavras": palavras,
            "linhas": todas_linhas,
            "paragrafos": paragrafos,
        }

    def _ocr_imagem_estruturado(self, caminho_imagem):
        """Executa OCR e retorna texto, dimensões e coordenadas."""

        dados = self._executar_tesseract_tsv(caminho_imagem)

        if not dados["palavras"]:
            raise OCRServiceError(
                "O OCR não conseguiu reconhecer palavras na imagem."
            )

        return dados

    def _ocr_imagens_extraidas(self, imagens):
        """Executa OCR nas imagens extraídas da página."""

        textos = []

        for imagem in imagens:
            try:
                texto = self._executar_tesseract(imagem)

            except OCRServiceError:
                # Uma imagem incompatível não deve impedir
                # o reconhecimento das demais imagens.
                continue

            if texto:
                textos.append(texto)

        return "\n\n".join(textos).strip()

    def _ocr_pagina_renderizada(
        self,
        caminho_pdf,
        numero_pagina,
        diretorio,
    ):
        """Utiliza a renderização da página como alternativa."""

        ferramenta = self._verificar_dependencia(
            self.pdftoppm,
            "pdftoppm (pacote poppler-utils)",
        )

        prefixo = Path(diretorio) / "renderizada"

        self._executar_comando(
            [
                ferramenta,
                "-f",
                str(numero_pagina),
                "-l",
                str(numero_pagina),
                "-singlefile",
                "-r",
                str(self.resolucao),
                "-png",
                str(caminho_pdf),
                str(prefixo),
            ],
            timeout=self.timeout_ocr,
            ferramenta="renderização da página",
        )

        imagem = prefixo.with_suffix(".png")

        if not imagem.exists():
            raise OCRServiceError(
                "O Poppler não gerou a imagem da página."
            )

        return self._executar_tesseract(imagem)

    def _ocr_pagina_renderizada_estruturado(
            self,
            caminho_pdf,
            numero_pagina,
            diretorio,
        ):
            """
            Renderiza a página inteira e retorna o OCR com coordenadas.

            As coordenadas correspondem à imagem completa da página,
            permitindo posicionar uma camada de texto sobre o PDF.js.
            """

            ferramenta = self._verificar_dependencia(
                self.pdftoppm,
                "pdftoppm (pacote poppler-utils)",
            )

            prefixo = Path(diretorio) / "renderizada"

            self._executar_comando(
                [
                    ferramenta,
                    "-f",
                    str(numero_pagina),
                    "-l",
                    str(numero_pagina),
                    "-singlefile",
                    "-r",
                    str(self.resolucao),
                    "-png",
                    str(caminho_pdf),
                    str(prefixo),
                ],
                timeout=self.timeout_ocr,
                ferramenta="renderização da página para OCR",
            )

            imagem = prefixo.with_suffix(".png")

            if not imagem.exists():
                raise OCRServiceError(
                    "O Poppler não gerou a imagem da página."
                )

            return self._ocr_imagem_estruturado(imagem)

    def extrair_dados_ocr_pagina(
        self,
        caminho_pdf,
        numero_pagina,
    ):
        """
        Retorna o reconhecimento OCR estruturado de uma página.

        Diferentemente do OCR convencional, este método preserva
        as coordenadas de cada palavra para permitir sua seleção
        com o mouse no visualizador PDF.js.
        """

        caminho = self._validar_arquivo(caminho_pdf)

        self._validar_pagina(numero_pagina)

        self._validar_pagina_documento(
            caminho,
            numero_pagina,
        )

        with tempfile.TemporaryDirectory(
            prefix="pdf-translator-ocr-selecao-"
        ) as diretorio:

            dados = self._ocr_pagina_renderizada_estruturado(
                caminho,
                numero_pagina,
                diretorio,
            )

            if not dados["palavras"]:
                raise OCRServiceError(
                    "O OCR não conseguiu reconhecer palavras "
                    "nesta página."
                )

            return dados

    def executar_ocr(self, caminho_pdf, numero_pagina):
        """Extrai imagens originais e executa OCR na página."""

        caminho = self._validar_arquivo(caminho_pdf)
        self._validar_pagina(numero_pagina)
        self._validar_pagina_documento(caminho, numero_pagina)

        with tempfile.TemporaryDirectory(
            prefix="pdf-translator-ocr-"
        ) as diretorio:

            imagens = self._extrair_imagens(
                caminho,
                numero_pagina,
                diretorio,
            )

            if imagens:
                texto = self._ocr_imagens_extraidas(imagens)

                if texto:
                    return texto

            return self._ocr_pagina_renderizada(
                caminho,
                numero_pagina,
                diretorio,
            )

    def extrair_texto_pagina(self, caminho_pdf, numero_pagina):
        """
        Extrai o texto de uma página.

        Prioriza a camada textual nativa. Caso esteja vazia,
        executa OCR automaticamente.
        """

        texto = self.extrair_texto_nativo(
            caminho_pdf,
            numero_pagina,
        )

        if texto:
            return texto

        return self.executar_ocr(
            caminho_pdf,
            numero_pagina,
        )
