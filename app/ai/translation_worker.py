from PySide6.QtCore import QObject, Signal, Slot

from app.ai.translation_service import TranslationService


class TranslationWorker(QObject):
    """Executa o carregamento e a tradução em segundo plano."""

    modelo_carregado = Signal()
    traducao_concluida = Signal(str, str)
    erro_ocorrido = Signal(str)
    modelo_descarregado = Signal()

    solicitar_traducao = Signal(str)
    solicitar_encerramento = Signal()

    def __init__(self):
        super().__init__()

        self.servico = TranslationService()

        self.solicitar_traducao.connect(self.traduzir)
        self.solicitar_encerramento.connect(self.encerrar)

    @Slot()
    def carregar_modelo(self):
        """Carrega o modelo na thread de processamento."""

        try:
            self.servico.carregar_modelo()
            self.modelo_carregado.emit()

        except Exception as erro:
            self.erro_ocorrido.emit(str(erro))

    @Slot(str)
    def traduzir(self, texto):
        """Realiza a tradução em segundo plano."""

        try:
            traducao = self.servico.traduzir(texto)

            self.traducao_concluida.emit(
                texto,
                traducao
            )

        except Exception as erro:
            self.erro_ocorrido.emit(str(erro))

    @Slot()
    def encerrar(self):
        """Libera o modelo antes de finalizar a thread."""

        self.servico.descarregar_modelo()
        self.modelo_descarregado.emit()