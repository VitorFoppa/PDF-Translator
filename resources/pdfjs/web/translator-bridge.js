
/**
 * Integra o leitor PDF.js com o Python através do QWebChannel.
 */

(function () {
    "use strict";

    let comunicacaoPython = null;

    /**
     * Inicializa o canal de comunicação.
     */
    function iniciarComunicacao() {
        if (typeof QWebChannel === "undefined") {
            console.error("QWebChannel não está disponível.");
            return;
        }

        new QWebChannel(qt.webChannelTransport, function (channel) {
            comunicacaoPython = channel.objects.pdfTranslatorBridge;

            console.log("Comunicação com Python estabelecida.");
        });
    }

    /**
     * Captura o texto selecionado no documento.
     */
    function obterTextoSelecionado() {
        const selecao = window.getSelection();

        if (!selecao || selecao.isCollapsed) {
            return "";
        }

        return selecao.toString().trim();
    }

    /**
     * Intercepta o botão direito do mouse.
     */
    document.addEventListener("contextmenu", function (evento) {
        const texto = obterTextoSelecionado();

        if (!texto) {
            return;
        }

        // Impede a abertura do menu padrão do PDF.js.
        evento.preventDefault();

        if (!comunicacaoPython) {
            console.warn("A comunicação com Python ainda não está pronta.");
            return;
        }

        comunicacaoPython.receber_texto_selecionado(texto);

    }, true);

    iniciarComunicacao();

})();
