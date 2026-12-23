import time

from app.ai.translation_service import TranslationService


def main():
    """Avalia a tradução de um trecho acadêmico com o modelo ativo."""

    servico = TranslationService()

    texto = (
        "Soybean (Glycine max) is an economically important crop "
        "worldwide. Root and crown rot (RCR) is a soil-borne disease "
        "that can cause root damage, plant defoliation, reduced canopy "
        "development, and significant yield losses. The pathogen "
        "Calonectria ilicicola survives in the soil and infects soybean "
        "roots, especially under favorable environmental conditions. "
        "Previous studies have reported the occurrence of this disease "
        "in soybean production areas (Misonou, 1973; Ochi et al., 2014). "
        "Disease severity may increase during reproductive growth "
        "stages, particularly R4 and R5."
    )

    try:
        print("=" * 65)
        print("TESTE DE QUALIDADE DA TRADUÇÃO")
        print("=" * 65)

        servico.carregar_modelo()

        print(f"\nModelo: {servico.caminho_modelo.name}")

        print("\nTEXTO ORIGINAL:")
        print(texto)

        print("\nTraduzindo...")
        inicio = time.perf_counter()

        traducao = servico.traduzir(texto)

        duracao = time.perf_counter() - inicio

        print("\nTRADUÇÃO:")
        print(traducao)

        print(f"\nTempo de tradução: {duracao:.2f} segundos")

        print("\nVERIFICAÇÕES AUTOMÁTICAS:")
        verificacoes = {
            "Nome científico Glycine max": "Glycine max" in traducao,
            "Patógeno Calonectria ilicicola": (
                "Calonectria ilicicola" in traducao
            ),
            "Sigla RCR": "RCR" in traducao,
            "Citações científicas": (
                "Misonou, 1973" in traducao
                and "Ochi et al., 2014" in traducao
            ),
            "Estádios R4 e R5": (
                "R4" in traducao and "R5" in traducao
            ),
        }

        for descricao, resultado in verificacoes.items():
            status = "OK" if resultado else "VERIFICAR"
            print(f"[{status}] {descricao}")

    except Exception as erro:
        print(f"\nErro durante o teste: {erro}")

    finally:
        servico.descarregar_modelo()


if __name__ == "__main__":
    main()