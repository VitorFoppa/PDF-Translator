# Arquitetura do PDF-Translator

## 1. Visão geral

O PDF-Translator é uma aplicação desktop em Python, com interface PySide6, leitor PDF.js e tradução por modelos de linguagem executados localmente. O aplicativo permite traduzir texto nativo de PDFs e texto reconhecido em documentos digitalizados.

Para PDFs escaneados, o Tesseract fornece o texto e suas coordenadas. A aplicação utiliza essas informações para criar uma camada transparente sobre a página do PDF.js. Essa camada torna o texto reconhecido selecionável com o mouse e integra a seleção OCR ao mesmo fluxo de tradução já utilizado por documentos com texto nativo.

A tradução e o OCR são subsistemas independentes: o OCR converte conteúdo visual em texto; o modelo GGUF traduz esse texto.

### 1.1 Tecnologias

| Tecnologia | Responsabilidade |
|---|---|
| Python 3.12 | Linguagem principal |
| PySide6 | Interface desktop |
| Qt WebEngine | Execução do visualizador web |
| QWebChannel | Comunicação Python/JavaScript |
| PDF.js | Renderização e interação com PDFs |
| llama-cpp-python | Inferência local |
| GGUF | Formato dos modelos |
| Poppler | Extração de texto/imagens e renderização |
| Tesseract OCR | Reconhecimento de caracteres |

## 2. Organização em camadas

### 2.1 Apresentação

A camada de apresentação é responsável pela janela principal, menus, controles do leitor, gerenciamento de modelos e apresentação das traduções. É implementada com PySide6.

### 2.2 Integração PDF.js / Python

O PDF.js é executado no Qt WebEngine. O QWebChannel disponibiliza uma ponte para encaminhar ao Python:
- texto selecionado no PDF;
- solicitações de OCR estruturado de uma página;
- solicitações de tradução de página;
- informações de navegação e erros.

O Python encaminha os resultados de OCR estruturado ao JavaScript para a criação ou atualização da camada selecionável.

### 2.3 Serviços de PDF e OCR

`app/pdf/ocr_service.py` centraliza a extração e o reconhecimento. O serviço pode:
- verificar e validar o arquivo e a página;
- consultar texto nativo;
- extrair imagens com `pdfimages`;
- renderizar a página com `pdftoppm` quando necessário;
- executar o Tesseract;
- produzir texto simples para tradução de página;
- produzir dados estruturados TSV com palavras, coordenadas, dimensões, confiança e agrupamentos de linhas/parágrafos.

O OCR estruturado é utilizado para posicionar os elementos de texto sobre a página. Os arquivos intermediários são temporários.

### 2.4 Worker OCR

`app/pdf/ocr_worker.py` executa o reconhecimento fora da thread da interface. O worker recebe o caminho do PDF e o número da página, chama o serviço e emite sinais de conclusão ou erro.

A janela principal mantém o cache dos resultados estruturados por documento e página, evitando repetir o OCR desnecessariamente durante a sessão. A camada é solicitada sob demanda para páginas sem texto nativo.

### 2.5 Camada JavaScript de seleção OCR

`resources/pdfjs/web/translator-bridge.js` integra o PDF.js à aplicação. Em termos gerais, essa camada:
1. identifica a página atual e verifica se há texto nativo;
2. solicita OCR estruturado quando a página não possui texto selecionável;
3. recebe os dados estruturados enviados pelo Python;
4. cria elementos de texto transparentes, posicionados conforme as coordenadas reconhecidas;
5. permite a seleção pelo mouse;
6. encaminha a seleção pelo mecanismo de captura já utilizado pelo texto nativo.

A camada OCR é auxiliar e não altera o arquivo PDF. A seleção obtida por ela chega ao Python como texto, permitindo reutilizar o serviço de tradução sem acoplar o mecanismo de IA ao Tesseract.

### 2.6 Inteligência artificial

O subsistema `app/ai` administra modelos GGUF e executa a tradução por `llama-cpp-python`. O serviço de tradução recebe texto puro, sem precisar conhecer se sua origem foi a camada nativa do PDF ou o OCR.

### 2.7 Gerenciador de modelos

O gerenciador disponibiliza o catálogo, identifica modelos instalados, realiza downloads, valida SHA-256 e controla o modelo ativo. É independente do serviço OCR.

## 3. Inicialização

O módulo `app.main` inicializa o ambiente Qt, cria a janela principal, configura o visualizador PDF.js e estabelece a comunicação QWebChannel. Os workers são preparados para as operações assíncronas.

O modelo de IA não precisa ser carregado na inicialização da interface. O OCR também não processa o documento inteiro na abertura: é acionado por página quando necessário.

## 4. Fluxo de seleção e tradução

### 4.1 PDF com texto nativo

1. O usuário seleciona um trecho no PDF.js.
2. O JavaScript captura a seleção.
3. O QWebChannel encaminha o texto ao Python.
4. A interface aciona o fluxo de tradução.
5. O worker de tradução executa a inferência local.
6. A interface apresenta o resultado.

### 4.2 PDF digitalizado: seleção de trecho

1. O PDF.js identifica que a página não possui texto nativo selecionável.
2. O JavaScript solicita OCR estruturado para a página.
3. A janela principal verifica o cache e encaminha a solicitação ao worker OCR quando necessário.
4. O serviço renderiza ou extrai a imagem da página e executa o Tesseract em modo TSV.
5. O worker retorna o texto e as coordenadas das palavras.
6. A janela principal armazena os dados em cache e os envia ao JavaScript.
7. O JavaScript cria uma camada transparente de texto sobre a página.
8. O usuário seleciona uma palavra ou trecho com o mouse.
9. A seleção é capturada pelo mesmo mecanismo utilizado para texto nativo.
10. O Python recebe o texto e aciona o fluxo habitual de tradução.

### 4.3 PDF digitalizado: tradução da página inteira

1. O usuário solicita a tradução da página.
2. O PDF.js tenta obter o texto nativo.
3. Se houver texto, encaminha-o ao fluxo de tradução.
4. Se não houver texto, solicita o OCR convencional da página.
5. O serviço OCR reconhece o conteúdo.
6. O texto reconhecido é encaminhado ao serviço de tradução.
7. A interface apresenta o resultado.

A tradução de página inteira e a camada OCR selecionável compartilham o serviço de reconhecimento, mas utilizam saídas diferentes: texto corrido para tradução integral e dados estruturados para posicionamento e seleção.

## 5. Processamento OCR estruturado

A saída TSV do Tesseract contém informações por palavra, incluindo texto, posição, largura, altura, confiança e identificadores de bloco/parágrafo/linha.

O serviço organiza esses dados em estruturas que permitem:
- reconstruir o texto reconhecido;
- manter agrupamentos de leitura;
- posicionar palavras na página;
- criar elementos selecionáveis sobre a renderização do PDF.js.

As coordenadas são relacionadas às dimensões da imagem utilizada no reconhecimento. O posicionamento visual depende da correspondência entre a imagem OCR e a área de exibição da página. Rotação, escala e layouts complexos são pontos importantes para validação.

## 6. Processamento assíncrono e cache

Tradução, download de modelos e OCR podem consumir recursos. Por isso, são executados em workers separados da interface.

O worker OCR emite sinais de conclusão e erro. A janela principal atualiza o cache e encaminha os dados à camada JavaScript. O cache estruturado é associado ao caminho do documento e ao número da página, evitando novas execuções enquanto os dados permanecerem válidos na sessão.

O reconhecimento é acionado sob demanda, em vez de processar todas as páginas antecipadamente.

## 7. Armazenamento

Os modelos GGUF são armazenados no diretório de dados do usuário:

```text
~/.local/share/pdf-translator/models/
```

As configurações são mantidas no local de configuração definido pela aplicação por meio de `QStandardPaths`. Documentos PDF são abertos a partir do caminho escolhido pelo usuário. Arquivos intermediários do OCR são temporários e removidos após o processamento.

## 8. Componentes principais

| Componente | Responsabilidade |
|---|---|
| `app.main` | Inicialização |
| `app.ai.model_catalog` | Catálogo de modelos |
| `app.ai.model_manager` | Instalação e ativação dos modelos |
| `app.ai.translation_service` | Inferência e tradução |
| `app.interface.main_window` | Janela principal e coordenação |
| `app.interface.translation_popup` | Apresentação da tradução |
| `app.pdf.bridge` | Comunicação QWebChannel |
| `app.pdf.local_server` | Servidor HTTP local para PDF.js |
| `app.pdf.ocr_service` | Extração e reconhecimento OCR |
| `app.pdf.ocr_worker` | Execução assíncrona do OCR |
| `resources/pdfjs/web/translator-bridge.js` | Integração JavaScript e camada selecionável OCR |

## 9. Tratamento de erros

A aplicação deve tratar, entre outros, os seguintes cenários:
- PDF inválido, inacessível ou sem página solicitada;
- falha no carregamento do PDF.js ou QWebChannel;
- ausência de ferramentas Poppler/Tesseract;
- falha na extração, renderização ou execução do Tesseract;
- ausência de texto reconhecível;
- falha de comunicação entre worker e janela principal;
- ausência de modelo, falha no carregamento ou erro de inferência.

Sempre que possível, a interface apresenta uma mensagem compreensível e mantém detalhes técnicos disponíveis para diagnóstico.

## 10. Privacidade

O reconhecimento OCR e a inferência são executados localmente. O conteúdo dos documentos não precisa ser transmitido a serviços externos. A conexão com a internet é utilizada para operações como o download inicial de modelos.

## 11. Limitações conhecidas

- O par de idiomas inicial é Inglês → Português (Brasil).
- O OCR é executado por página e sob demanda.
- A precisão depende da qualidade, resolução e orientação da imagem.
- Documentos com múltiplas colunas, rotação, tabelas ou conteúdo misto podem apresentar dificuldades na ordem de leitura e no alinhamento da camada.
- A camada OCR é temporária e não modifica o PDF.
- A aplicação não gera um novo PDF traduzido.
- A qualidade da tradução depende do modelo GGUF e do hardware.

## 12. Evolução

A arquitetura permite adicionar novos modelos, idiomas, melhorias no reconhecimento de layouts, refinamentos de posicionamento da camada OCR, otimizações de memória e novos recursos de apresentação sem misturar as responsabilidades de OCR e tradução.
