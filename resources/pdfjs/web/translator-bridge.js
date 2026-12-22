
/**
 * Integra o leitor PDF.js com o Python através do QWebChannel.
 */

(function () {
    "use strict";

    let comunicacaoPython = null;
    let eventosNavegacaoConectados = false;

    /**
     * Inicializa o canal de comunicação com Python.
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
     * Envia a página atual e o total de páginas ao Python.
     */
    function enviarInformacaoPagina(paginaAtual, totalPaginas) {
        if (!comunicacaoPython) {
            return;
        }

        comunicacaoPython.atualizar_pagina(
            paginaAtual,
            totalPaginas
        );
    }

    /**
     * Extrai o texto completo da página atual e envia ao Python.
     */
    function traduzirPaginaAtual() {
        if (!comunicacaoPython) {
            console.warn("Comunicação com Python ainda não está pronta.");
            return "comunicacao_indisponivel";
        }

        const aplicacao = window.PDFViewerApplication;

        if (
            !aplicacao ||
            !aplicacao.pdfDocument ||
            !aplicacao.pdfViewer
        ) {
            return "pdf_indisponivel";
        }

        const numeroPagina = aplicacao.pdfViewer.currentPageNumber;

        aplicacao.pdfDocument.getPage(numeroPagina)
            .then(function (pagina) {
                return pagina.getTextContent();
            })
            .then(function (conteudo) {
                const texto = conteudo.items
                    .map(function (item) {
                        return item.str +
                            (item.hasEOL ? "\n" : " ");
                    })
                    .join("")
                    .trim();

                if (!texto) {
                    console.log(
                        "Página " + numeroPagina +
                        " sem texto nativo. Solicitando OCR."
                    );

                    comunicacaoPython.solicitar_ocr_pagina(
                        numeroPagina
                    );
                    return;
                }

                console.log(
                    "Página " + numeroPagina +
                    " extraída. Caracteres: " + texto.length
                );

                comunicacaoPython.receber_pagina_para_traduzir(
                    texto
                );
            })
            .catch(function (erro) {
                console.error("Erro ao extrair página:", erro);

                comunicacaoPython.receber_erro_pagina(
                    "Erro ao extrair a página: " + erro.message
                );
            });

        return "iniciado";
    }

    /**
     * Disponibiliza a função para o botão da aplicação Python.
     */
    window.PDFTranslatorBridge = {
        traduzirPaginaAtual: traduzirPaginaAtual
    };

    /**
     * Conecta os eventos de navegação do PDF.js.
     */
    function conectarEventosNavegacao() {
        if (eventosNavegacaoConectados) {
            return;
        }

        const aplicacao = window.PDFViewerApplication;

        if (!aplicacao || !aplicacao.eventBus) {
            console.error("EventBus do PDF.js não está disponível.");
            return;
        }

        eventosNavegacaoConectados = true;

        aplicacao.eventBus.on("pagechanging", function (evento) {
            enviarInformacaoPagina(
                evento.pageNumber,
                aplicacao.pagesCount
            );
        });

        aplicacao.eventBus.on("pagesloaded", function () {
            enviarInformacaoPagina(
                aplicacao.page,
                aplicacao.pagesCount
            );
        });

        console.log("Eventos de navegação conectados.");
    }

    /**
     * Aguarda a inicialização do visualizador.
     */
    document.addEventListener("webviewerloaded", function () {
        const aplicacao = window.PDFViewerApplication;

        if (!aplicacao) {
            console.error("PDFViewerApplication não encontrada.");
            return;
        }

        aplicacao.initializedPromise.then(function () {
            conectarEventosNavegacao();
        });
    });

    /**
     * Intercepta o botão direito do mouse.
     */
    document.addEventListener("contextmenu", function (evento) {
        const texto = obterTextoSelecionado();

        if (!texto) {
            return;
        }

        evento.preventDefault();

        if (!comunicacaoPython) {
            console.warn("A comunicação com Python ainda não está pronta.");
            return;
        }

        comunicacaoPython.receber_texto_selecionado(texto);

    }, true);

    iniciarComunicacao();

})();
