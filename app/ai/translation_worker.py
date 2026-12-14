from PySide6.QtCore import QObject, Signal, Slot

from app.ai.translation_service import TranslationService


class TranslationWorker(QObject):
    """Executa as operações de IA em uma thread separada."""

    modelo_carregando = Signal(str)
    modelo_carregado = Signal()
    modelo_trocado = Signal(str)
    modelo_descarregado = Signal()

    traducao_concluida = Signal(str, str)
    erro_ocorrido = Signal(str)
    troca_modelo_falhou = Signal(str)

    solicitar_traducao = Signal(str)
    solicitar_troca_modelo = Signal(str)
    solicitar_encerramento = Signal()

    def __init__(self):
        super().__init__()

        self.servico = TranslationService()

        self.solicitar_traducao.connect(self.traduzir)
        self.solicitar_troca_modelo.connect(self.trocar_modelo)
        self.solicitar_encerramento.connect(self.encerrar)

    @Slot()
    def carregar_modelo(self):
        """Carrega o modelo selecionado nas configurações."""

        try:
            caminho = self.servico.gerenciador.obter_modelo_ativo()

            nome = caminho.name if caminho else "Nenhum modelo"

            self.modelo_carregando.emit(nome)
            self.servico.carregar_modelo()

            self.modelo_carregado.emit()

        except Exception as erro:
            self.erro_ocorrido.emit(str(erro))

    @Slot(str)
    def traduzir(self, texto):
        """Executa uma tradução com o modelo carregado."""

        try:
            traducao = self.servico.traduzir(texto)
            self.traducao_concluida.emit(texto, traducao)

        except Exception as erro:
            self.erro_ocorrido.emit(str(erro))

    @Slot(str)
    def trocar_modelo(self, novo_nome):
        """Descarrega o modelo atual e carrega o modelo selecionado."""

        gerenciador = self.servico.gerenciador

        modelo_anterior = self.servico.caminho_modelo

        if modelo_anterior is None:
            modelo_anterior = gerenciador.obter_modelo_ativo()

        nome_anterior = (
            modelo_anterior.name if modelo_anterior else None
        )

        if nome_anterior == novo_nome and self.servico.modelo is not None:
            self.modelo_trocado.emit(novo_nome)
            return

        self.modelo_carregando.emit(novo_nome)

        try:
            # Libera a memória ocupada pelo modelo anterior.
            self.servico.descarregar_modelo()

            # Atualiza a configuração com o novo modelo.
            gerenciador.ativar_modelo(novo_nome)

            # Carrega o novo modelo.
            self.servico.carregar_modelo()

            self.modelo_trocado.emit(novo_nome)

        except Exception as erro:
            mensagem = str(erro)

            # Se o novo modelo falhar, tenta restaurar o anterior.
            try:
                if nome_anterior:
                    gerenciador.ativar_modelo(nome_anterior)
                    self.servico.carregar_modelo()

                    mensagem += (
                        "\n\nO modelo anterior foi restaurado: "
                        f"{nome_anterior}"
                    )

                else:
                    self.servico.descarregar_modelo()

            except Exception as erro_restauracao:
                mensagem += (
                    "\n\nTambém não foi possível restaurar "
                    "o modelo anterior: "
                    f"{erro_restauracao}"
                )

            self.troca_modelo_falhou.emit(mensagem)

    @Slot()
    def encerrar(self):
        """Descarrega o modelo antes de encerrar a thread."""

        try:
            self.servico.descarregar_modelo()
        finally:
            self.modelo_descarregado.emit()