
import sys
from pathlib import Path
from time import perf_counter

# Permite executar o arquivo diretamente pela pasta tests.
RAIZ_PROJETO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ_PROJETO))

from app.pdf.ocr_service import OCRService, OCRServiceError


FRASES_ESPERADAS = [
    "Teste de reconhecimento de texto",
    "A agricultura brasileira possui grande importância econômica",
    "O cultivo da soja depende de condições adequadas de solo e clima",
    "Soil acidity affects soybean crop development",
    "The recommended lime application rate depends on soil analysis",
]


def normalizar_texto(texto):
    """Normaliza espaços e diferenças entre maiúsculas e minúsculas."""

    return " ".join(texto.lower().split())


def testar_documento(servico, caminho_pdf, numero_pagina, origem_esperada):
    caminho_pdf = Path(caminho_pdf)

    print("\n" + "=" * 60)
    print(f"DOCUMENTO: {caminho_pdf.name}")
    print("=" * 60)

    inicio = perf_counter()

    try:
        texto_nativo = servico.extrair_texto_nativo(
            caminho_pdf,
            numero_pagina,
        )

        origem = "Texto nativo" if texto_nativo else "OCR"

        texto = servico.extrair_texto_pagina(
            caminho_pdf,
            numero_pagina,
        )

        duracao = perf_counter() - inicio

        print(f"\nOrigem do texto: {origem}")
        print(f"Tempo total: {duracao:.2f} segundos")

        print("\nTexto extraído:")
        print("-" * 60)
        print(texto)
        print("-" * 60)

        if origem != origem_esperada:
            print(
                f"\nFALHA: origem esperada: {origem_esperada}; "
                f"origem encontrada: {origem}"
            )
            return False

        texto_normalizado = normalizar_texto(texto)

        frases_ausentes = [
            frase
            for frase in FRASES_ESPERADAS
            if normalizar_texto(frase) not in texto_normalizado
        ]

        if frases_ausentes:
            print("\nFALHA: frases não reconhecidas:")

            for frase in frases_ausentes:
                print(f"  - {frase}")

            return False

        print("\nTodas as frases esperadas foram encontradas.")
        return True

    except OCRServiceError as erro:
        print(f"\nERRO OCR: {erro}")
        return False


def main():
    if len(sys.argv) != 3:
        print(
            "Uso: python tests/test_ocr.py "
            "<pdf_textual> <pdf_escaneado>"
        )
        sys.exit(1)

    servico = OCRService()

    documento_textual = Path(sys.argv[1])
    documento_escaneado = Path(sys.argv[2])

    resultado_textual = testar_documento(
        servico,
        documento_textual,
        1,
        "Texto nativo",
    )

    resultado_escaneado = testar_documento(
        servico,
        documento_escaneado,
        1,
        "OCR",
    )

    print("\n" + "=" * 60)
    print("RESUMO DOS TESTES")
    print("=" * 60)

    print(
        "PDF textual:",
        "APROVADO" if resultado_textual else "REPROVADO",
    )

    print(
        "PDF escaneado:",
        "APROVADO" if resultado_escaneado else "REPROVADO",
    )

    if not resultado_textual or not resultado_escaneado:
        sys.exit(1)

    print("\nTODOS OS TESTES FORAM APROVADOS.")


if __name__ == "__main__":
    main()
