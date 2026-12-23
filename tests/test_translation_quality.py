import pytest

from pathlib import Path

from app.ai.translation_service import TranslationService


@pytest.fixture
def servico():
    """Cria o serviço sem carregar um modelo GGUF."""
    return TranslationService()


def test_aceita_traducao_valida(servico):
    resposta = (
        "A agricultura desempenha um papel importante "
        "na economia global."
    )

    resultado = servico.extrair_traducao(resposta)

    assert resultado == resposta


def test_remove_espacos_extras(servico):
    resposta = "  A agricultura é importante.  \n"

    resultado = servico.extrair_traducao(resposta)

    assert resultado == "A agricultura é importante."


def test_remove_bloco_think_concluido(servico):
    resposta = (
        "<think>\n"
        "Analisando a tradução.\n"
        "</think>\n"
        "A agricultura é importante."
    )

    resultado = servico.extrair_traducao(resposta)

    assert resultado == "A agricultura é importante."


def test_rejeita_bloco_think_incompleto(servico):
    resposta = (
        "<think>\n"
        "Analisando a tradução."
    )

    with pytest.raises(RuntimeError):
        servico.extrair_traducao(resposta)


def test_rejeita_resposta_vazia(servico):
    with pytest.raises(RuntimeError):
        servico.extrair_traducao("")


def test_rejeita_resposta_apenas_com_espacos(servico):
    with pytest.raises(RuntimeError):
        servico.extrair_traducao("   \n  ")


def test_preserva_citacoes_cientificas(servico):
    resposta = (
        "A doença foi observada em soja "
        "(Misonou, 1973; Ochi et al., 2014)."
    )

    resultado = servico.extrair_traducao(resposta)

    assert "(Misonou, 1973; Ochi et al., 2014)" in resultado


def test_preserva_nome_cientifico(servico):
    resposta = (
        "A soja (Glycine max (L.) Merr.) "
        "é uma cultura agrícola importante."
    )

    resultado = servico.extrair_traducao(resposta)

    assert "Glycine max (L.) Merr." in resultado

def test_remove_introducao_gerada_pelo_modelo(servico):
    resposta = (
        "Aqui está a tradução da frase original "
        "do inglês para o português:\n\n"
        "A soja é uma cultura agrícola importante."
    )

    resultado = servico.extrair_traducao(resposta)

    assert resultado == (
        "A soja é uma cultura agrícola importante."
    )


def test_remove_introducao_alternativa(servico):
    resposta = (
        "Segue a tradução:\n\n"
        "A doença causa danos às plantas."
    )

    resultado = servico.extrair_traducao(resposta)

    assert resultado == (
        "A doença causa danos às plantas."
    )


def test_rejeita_paragrafo_repetido_anormalmente(servico):
    paragrafo = (
        "O aumento da doença foi observado "
        "durante o desenvolvimento da cultura."
    )

    resposta = "\n\n".join([paragrafo] * 3)

    with pytest.raises(RuntimeError):
        servico.extrair_traducao(resposta)


def test_aceita_repeticao_natural_de_termo_tecnico(servico):
    resposta = (
        "A soja apresentou sintomas da doença. "
        "A doença reduziu o desenvolvimento das plantas. "
        "A doença também afetou a produtividade."
    )

    resultado = servico.extrair_traducao(resposta)

    assert resultado == resposta


def test_aceita_paragrafos_diferentes(servico):
    resposta = (
        "A soja é uma cultura de grande importância econômica.\n\n"
        "O patógeno sobrevive no solo e infecta as raízes."
    )

    resultado = servico.extrair_traducao(resposta)

    assert resultado == resposta

def test_rejeita_frase_repetida_em_loop(servico):
    frase = (
        "O aumento da incidência da doença "
        "foi observado durante o desenvolvimento."
    )

    resposta = " ".join([frase] * 4)

    with pytest.raises(RuntimeError):
        servico.extrair_traducao(resposta)


def test_aceita_frase_repetida_duas_vezes(servico):
    frase = (
        "A incidência da doença aumentou durante "
        "o desenvolvimento da cultura."
    )

    resposta = f"{frase} {frase}"

    resultado = servico.extrair_traducao(resposta)

    assert resultado == resposta


def test_rejeita_resposta_interrompida_por_limite_de_tokens(servico):
    class ModeloFalso:
        def __call__(self, *args, **kwargs):
            return {
                "choices": [
                    {
                        "text": "A soja apresentou sintomas durante",
                        "finish_reason": "length",
                    }
                ]
            }

    servico.modelo = ModeloFalso()
    servico.caminho_modelo = Path(
        "Qwen2.5-0.5B-Instruct-Q4_K_M.gguf"
    )

    with pytest.raises(RuntimeError, match="limite de tokens"):
        servico.traduzir_bloco(
            "The soybean showed symptoms during",
            "English",
            "Brazilian Portuguese",
        )


def test_aceita_resposta_finalizada_normalmente(servico):
    class ModeloFalso:
        def __call__(self, *args, **kwargs):
            return {
                "choices": [
                    {
                        "text": "A soja apresentou sintomas.",
                        "finish_reason": "stop",
                    }
                ]
            }

    servico.modelo = ModeloFalso()
    servico.caminho_modelo = Path(
        "Qwen2.5-0.5B-Instruct-Q4_K_M.gguf"
    )

    resultado = servico.traduzir_bloco(
        "The soybean showed symptoms.",
        "English",
        "Brazilian Portuguese",
    )

    assert resultado == "A soja apresentou sintomas."

def test_rejeita_loop_com_variacao_de_pontuacao(servico):
    frase = (
        "O aumento da incidência da doença "
        "foi observado durante o desenvolvimento"
    )

    resposta = (
        f"{frase}. "
        f"{frase}! "
        f"{frase}."
    )

    with pytest.raises(RuntimeError):
        servico.extrair_traducao(resposta)


def test_rejeita_resposta_vazia_do_modelo(servico):
    class ModeloFalso:
        def __call__(self, *args, **kwargs):
            return {
                "choices": [
                    {
                        "text": "",
                        "finish_reason": "stop",
                    }
                ]
            }

    servico.modelo = ModeloFalso()
    servico.caminho_modelo = Path(
        "Qwen2.5-0.5B-Instruct-Q4_K_M.gguf"
    )

    with pytest.raises(RuntimeError):
        servico.traduzir_bloco(
            "The soybean showed symptoms.",
            "English",
            "Brazilian Portuguese",
        )


def test_rejeita_resposta_com_estrutura_invalida(servico):
    class ModeloFalso:
        def __call__(self, *args, **kwargs):
            return {"choices": []}

    servico.modelo = ModeloFalso()
    servico.caminho_modelo = Path(
        "Qwen2.5-0.5B-Instruct-Q4_K_M.gguf"
    )

    with pytest.raises(RuntimeError, match="resposta inválida"):
        servico.traduzir_bloco(
            "The soybean showed symptoms.",
            "English",
            "Brazilian Portuguese",
        )
