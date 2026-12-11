
from pathlib import Path
from time import perf_counter

from llama_cpp import Llama


def traduzir(modelo, texto):
    """Traduz um texto do inglês para o português."""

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

    inicio = perf_counter()

    resposta = modelo(
        prompt,
        temperature=0.1,
        max_tokens=256,
        stop=["<|im_end|>", "<|endoftext|>"]
    )

    tempo = perf_counter() - inicio

    traducao = resposta["choices"][0]["text"].strip()

    return traducao, tempo


def main():
    """Testa a qualidade e o desempenho do modelo."""

    caminho_modelo = (
        Path(__file__).resolve().parents[1]
        / "models"
        / "Qwen3-0.6B-Instruct-Q4_K_M.gguf"
    )

    print("=" * 55)
    print("TESTE DE TRADUÇÃO - QWEN3 0.6B INSTRUCT")
    print("=" * 55)

    print("\nCarregando modelo...")

    modelo = Llama(
        model_path=str(caminho_modelo),
        n_ctx=1024,
        n_threads=2,
        n_batch=128,
        use_mmap=True,
        use_mlock=False,
        verbose=False
    )

    print("Modelo carregado com sucesso!")

    textos = [
        (
            "Tradução geral",
            "Agriculture plays an important role in the global economy."
        ),
        (
            "Vocabulário agrícola",
            "Soil acidity affects soybean crop development."
        ),
        (
            "Texto técnico",
            "The recommended lime application rate depends on soil analysis."
        )
    ]

    tempos = []

    try:
        for categoria, texto in textos:
            print("\n" + "=" * 55)
            print(f"TESTE: {categoria}")
            print("=" * 55)

            print("\nTexto original:")
            print(texto)

            print("\nTraduzindo...")

            traducao, tempo = traduzir(modelo, texto)

            print("\nTradução:")
            print(traducao)

            print(f"\nTempo: {tempo:.2f} segundos")

            tempos.append(tempo)

        print("\n" + "=" * 55)
        print("RESUMO DOS TESTES")
        print("=" * 55)

        print(f"Quantidade de traduções: {len(tempos)}")
        print(f"Tempo total: {sum(tempos):.2f} segundos")
        print(f"Tempo médio: {sum(tempos) / len(tempos):.2f} segundos")

    finally:
        del modelo
        print("\nModelo descarregado da memória.")


if __name__ == "__main__":
    main()
