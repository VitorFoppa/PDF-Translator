
import sys
from pathlib import Path


def diretorio_base():
    """Retorna a raiz dos recursos da aplicação."""

    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)

    return Path(__file__).resolve().parents[1]


def caminho_recurso(*partes):
    """Retorna o caminho absoluto de um recurso da aplicação."""

    return diretorio_base().joinpath(*partes)
