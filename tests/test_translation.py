
from app.ai.translation_service import TranslationService


def main():
    """Testa o carregamento e a tradução."""

    servico = TranslationService()

    try:
        servico.carregar_modelo()

        texto = (
            "Agriculture plays an important role "
            "in the global economy."
        )

        print("\nTexto original:")
        print(texto)

        print("\nTraduzindo...")

        traducao = servico.traduzir(texto)

        print("\nTradução:")
        print(traducao)

    except Exception as erro:
        print(f"\nErro durante o teste: {erro}")

    finally:
        servico.descarregar_modelo()


if __name__ == "__main__":
    main()
