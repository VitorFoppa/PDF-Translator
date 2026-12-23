
/**
 * Integra o PDF.js com Python através do QWebChannel.
 * Permite selecionar texto de PDFs escaneados utilizando OCR.
 */

(function () {
    "use strict";

    let comunicacaoPython = null;
    let eventosNavegacaoConectados = false;

    const paginasSolicitadas = new Set();

    const ID_CAMADA_OCR = "pdf-translator-ocr-layer";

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

            const aplicacao = window.PDFViewerApplication;

            if (
                aplicacao &&
                aplicacao.pdfViewer &&
                aplicacao.pdfViewer.currentPageNumber
            ) {
                verificarPaginaParaOCR(
                    aplicacao.pdfViewer.currentPageNumber
                );
            }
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
     * Envia informações de navegação ao Python.
     */
    function enviarInformacaoPagina(
        paginaAtual,
        totalPaginas
    ) {
        if (!comunicacaoPython) {
            return;
        }

        comunicacaoPython.atualizar_pagina(
            paginaAtual,
            totalPaginas
        );
    }

    /**
     * Solicita OCR estruturado caso a página não possua
     * texto nativo selecionável.
     */
    function verificarPaginaParaOCR(numeroPagina) {
        if (!comunicacaoPython || numeroPagina < 1) {
            return;
        }

        const aplicacao = window.PDFViewerApplication;

        if (!aplicacao || !aplicacao.pdfDocument) {
            return;
        }

        if (paginasSolicitadas.has(numeroPagina)) {
            return;
        }

        aplicacao.pdfDocument.getPage(numeroPagina)
            .then(function (pagina) {
                return pagina.getTextContent();
            })
            .then(function (conteudo) {
                const possuiTextoNativo = conteudo.items.some(
                    function (item) {
                        return item.str && item.str.trim();
                    }
                );

                if (possuiTextoNativo) {
                    return;
                }

                console.log(
                    "Página " + numeroPagina +
                    " sem texto nativo. Solicitando OCR estruturado."
                );

                paginasSolicitadas.add(numeroPagina);

                comunicacaoPython.solicitar_ocr_estruturado(
                    numeroPagina
                );
            })
            .catch(function (erro) {
                console.error(
                    "Erro ao verificar texto nativo:",
                    erro
                );
            });
    }

/**
 * Cria um elemento selecionável para uma linha OCR.
 */
    function criarElementoLinha(
        linha,
        larguraPagina,
        alturaPagina,
        escalaY
    ) {
        const elemento = document.createElement("span");

        const esquerda =
            (linha.x / larguraPagina) * 100;

        const topo =
            (linha.y / alturaPagina) * 100;

        const largura =
            (linha.largura / larguraPagina) * 100;

        const altura =
            (linha.altura / alturaPagina) * 100;

        elemento.textContent = linha.texto;

        elemento.style.position = "absolute";
        elemento.style.left = esquerda + "%";
        elemento.style.top = topo + "%";
        elemento.style.width = largura + "%";
        elemento.style.height = altura + "%";

        elemento.style.fontSize = Math.max(
            1,
            linha.altura * escalaY * 0.80
        ) + "px";

        elemento.style.lineHeight = "1";
        elemento.style.whiteSpace = "pre";
        elemento.style.overflow = "visible";

        elemento.style.color = "transparent";
        elemento.style.webkitTextFillColor = "transparent";

        elemento.style.cursor = "text";
        elemento.style.userSelect = "text";
        elemento.style.webkitUserSelect = "text";

        elemento.style.pointerEvents = "auto";

        elemento.dataset.ocrLinha = "true";

        return elemento;
    }

    /**
     * Cria a camada invisível sobre a página do PDF.js.
     */
    function criarCamadaOCR(
        numeroPagina,
        dados
    ) {
        const aplicacao = window.PDFViewerApplication;

        if (!aplicacao || !aplicacao.pdfViewer) {
            return;
        }

        const pagina = document.querySelector(
            '.page[data-page-number="' + numeroPagina + '"]'
        );

        if (!pagina) {
            console.warn(
                "Elemento da página " + numeroPagina +
                " ainda não está disponível."
            );
            return;
        }

        const larguraImagem = dados.largura_imagem;
        const alturaImagem = dados.altura_imagem;

        if (
            !larguraImagem ||
            !alturaImagem ||
            !Array.isArray(dados.linhas)
        ) {
            console.error("Dados OCR inválidos.");
            return;
        }

        // Remove uma camada anterior, se existir.
        const camadaAnterior = pagina.querySelector(
            "#" + ID_CAMADA_OCR
        );

        if (camadaAnterior) {
            camadaAnterior.remove();
        }

        const camada = document.createElement("div");

        camada.id = ID_CAMADA_OCR;
        camada.dataset.pagina = numeroPagina;

        camada.style.position = "absolute";
        camada.style.inset = "0";
        camada.style.width = "100%";
        camada.style.height = "100%";

        camada.style.overflow = "hidden";
        camada.style.zIndex = "5";

        camada.style.background = "transparent";

        camada.style.pointerEvents = "none";
        camada.style.userSelect = "text";
        camada.style.webkitUserSelect = "text";

        const inicioCriacao = performance.now();

        const escalaY = pagina.clientHeight / alturaImagem;

        dados.linhas.forEach(function (linha) {
            const elemento = criarElementoLinha(
                linha,
                larguraImagem,
                alturaImagem,
                escalaY
            );

            camada.appendChild(elemento);
        });

        pagina.appendChild(camada);

        const tempoCriacao = performance.now() - inicioCriacao;

        console.log(
            "[OCR PERFORMANCE]",
            "Página:", numeroPagina,
            "| Linhas:", dados.linhas.length,
            "| Tempo:", tempoCriacao.toFixed(2), "ms"
        );
    }

    /**
     * Recebe os dados estruturados enviados pelo Python.
     */
    function aplicarOCRPagina(numeroPagina, dadosJSON) {
        try {
            const dados = JSON.parse(dadosJSON);

            criarCamadaOCR(numeroPagina, dados);

        } catch (erro) {
            console.error(
                "Erro ao aplicar camada OCR:",
                erro
            );
        }
    }

    /**
     * Extrai o texto completo da página atual.
     */
    function traduzirPaginaAtual() {
        if (!comunicacaoPython) {
            console.warn(
                "Comunicação com Python ainda não está pronta."
            );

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

        const numeroPagina =
            aplicacao.pdfViewer.currentPageNumber;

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
                    comunicacaoPython.solicitar_ocr_pagina(
                        numeroPagina
                    );

                    return;
                }

                comunicacaoPython.receber_pagina_para_traduzir(
                    texto
                );
            })
            .catch(function (erro) {
                console.error(
                    "Erro ao extrair página:",
                    erro
                );

                comunicacaoPython.receber_erro_pagina(
                    "Erro ao extrair a página: " + erro.message
                );
            });

        return "iniciado";
    }

    /**
     * Disponibiliza as funções para Python.
     */
    window.PDFTranslatorBridge = {
        traduzirPaginaAtual: traduzirPaginaAtual,
        aplicarOCRPagina: aplicarOCRPagina
    };

    /**
     * Conecta os eventos de navegação e renderização.
     */
    function conectarEventosNavegacao() {
        if (eventosNavegacaoConectados) {
            return;
        }

        const aplicacao = window.PDFViewerApplication;

        if (!aplicacao || !aplicacao.eventBus) {
            console.error(
                "EventBus do PDF.js não está disponível."
            );

            return;
        }

        eventosNavegacaoConectados = true;

        aplicacao.eventBus.on(
            "pagechanging",
            function (evento) {
                enviarInformacaoPagina(
                    evento.pageNumber,
                    aplicacao.pagesCount
                );
            }
        );

        aplicacao.eventBus.on(
            "pagesloaded",
            function () {
                enviarInformacaoPagina(
                    aplicacao.page,
                    aplicacao.pagesCount
                );

                verificarPaginaParaOCR(
                    aplicacao.pdfViewer.currentPageNumber
                );
            }
        );

        // Detecta páginas renderizadas, inclusive durante a navegação.
        aplicacao.eventBus.on(
            "pagerendered",
            function (evento) {
                verificarPaginaParaOCR(
                    evento.pageNumber
                );
            }
        );

        console.log("Eventos de navegação conectados.");
    }

    /**
     * Aguarda a inicialização do PDF.js.
     */
    document.addEventListener(
        "webviewerloaded",
        function () {
            const aplicacao = window.PDFViewerApplication;

            if (!aplicacao) {
                console.error(
                    "PDFViewerApplication não encontrada."
                );

                return;
            }

            aplicacao.initializedPromise.then(
                conectarEventosNavegacao
            );
        }
    );

    /**
     * Intercepta o botão direito do mouse.
     *
     * Funciona tanto para texto nativo quanto para texto OCR.
     */
    document.addEventListener(
        "contextmenu",
        function (evento) {
            const texto = obterTextoSelecionado();

            if (!texto) {
                return;
            }

            evento.preventDefault();

            if (!comunicacaoPython) {
                console.warn(
                    "A comunicação com Python ainda não está pronta."
                );

                return;
            }

            comunicacaoPython.receber_texto_selecionado(
                texto
            );

        },
        true
    );

    iniciarComunicacao();

})();
