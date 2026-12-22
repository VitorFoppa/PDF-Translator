# Arquitetura do PDF-Translator

## 1. Visão Geral

O PDF-Translator é uma aplicação desktop desenvolvida em Python, com interface gráfica baseada em PySide6, destinada à leitura de documentos PDF e à tradução de textos utilizando modelos de Inteligência Artificial executados localmente.

A aplicação integra um visualizador de PDF baseado em PDF.js com um mecanismo de tradução local implementado por meio de `llama-cpp-python`, permitindo que o usuário selecione trechos de um documento e solicite sua tradução sem depender de serviços externos.

Além da tradução de documentos com camada de texto nativa, a aplicação possui um sistema de Reconhecimento Óptico de Caracteres (OCR), que permite identificar e traduzir o conteúdo de páginas digitalizadas que não possuem texto selecionável.

O OCR utiliza ferramentas locais do Poppler e o Tesseract, sem depender dos modelos GGUF utilizados pelo mecanismo de tradução.

A arquitetura foi planejada considerando:

- Execução completamente local da tradução e do reconhecimento OCR.
- Baixo consumo de recursos computacionais.
- Separação de responsabilidades entre interface, leitura de documentos, reconhecimento de texto e inteligência artificial.
- Gerenciamento interno dos modelos de linguagem.
- Comunicação entre Python e JavaScript.
- Processamento assíncrono para evitar bloqueios na interface.
- Facilidade de manutenção e expansão do projeto.

### 1.1 Tecnologias utilizadas

| Tecnologia | Responsabilidade |
|---|---|
| Python 3.12 | Linguagem principal |
| PySide6 | Interface gráfica desktop |
| Qt WebEngine | Exibição do visualizador PDF |
| PDF.js | Renderização e interação com documentos PDF |
| QWebChannel | Comunicação entre Python e JavaScript |
| llama-cpp-python | Execução local dos modelos GGUF |
| GGUF | Formato dos modelos de linguagem |
| Poppler | Extração de texto, imagens e renderização de PDFs |
| Tesseract OCR | Reconhecimento óptico de caracteres |
| CMake | Configuração da compilação de dependências |

---

## 2. Arquitetura Geral

A aplicação utiliza uma arquitetura modular, organizada em camadas de responsabilidade.

Cada camada possui uma função específica e se comunica com as demais por meio de interfaces definidas.

### 2.1 Camadas da aplicação

**1. Camada de apresentação**

Responsável pela interface gráfica e pela interação com o usuário.

Principais responsabilidades:

- Exibir o visualizador de PDF.
- Apresentar os controles de navegação.
- Receber textos selecionados pelo usuário.
- Exibir as traduções.
- Apresentar a janela de gerenciamento de modelos.
- Exibir mensagens de erro e estados de processamento.

Tecnologia principal: PySide6.

**2. Camada de integração**

Responsável pela comunicação entre a interface Python e o visualizador executado no Qt WebEngine.

Principais responsabilidades:

- Estabelecer a comunicação utilizando QWebChannel.
- Receber textos selecionados no PDF.
- Encaminhar solicitações de tradução.
- Solicitar o reconhecimento OCR quando necessário.
- Devolver os resultados para a interface.
- Coordenar a interação entre os componentes Python e JavaScript.

**3. Camada de serviços**

Responsável pelas operações principais da aplicação.

Principais responsabilidades:

- Coordenar solicitações de tradução.
- Gerenciar o carregamento dos modelos.
- Controlar o processamento assíncrono.
- Coordenar downloads e operações relacionadas aos modelos.
- Extrair texto nativo dos documentos.
- Coordenar o reconhecimento OCR de páginas digitalizadas.
- Centralizar regras de negócio.

**4. Camada de inteligência artificial**

Responsável pela execução local dos modelos de linguagem.

Principais responsabilidades:

- Carregar modelos GGUF.
- Gerenciar a instância de inferência.
- Preparar os prompts de tradução.
- Executar a geração de texto.
- Retornar o resultado da tradução.

Tecnologia principal: llama-cpp-python.

**5. Camada de reconhecimento OCR**

Responsável por reconhecer textos presentes em imagens incorporadas aos documentos PDF.

Principais responsabilidades:

- Verificar a disponibilidade das ferramentas externas.
- Validar arquivos PDF e páginas solicitadas.
- Identificar a existência de texto nativo.
- Extrair imagens incorporadas aos documentos.
- Executar o Tesseract para reconhecimento de caracteres.
- Utilizar a renderização da página como alternativa quando necessário.
- Organizar o texto reconhecido em palavras, linhas e parágrafos.
- Gerenciar arquivos temporários durante o processamento.

Tecnologias principais: Poppler e Tesseract OCR.

**6. Camada de gerenciamento de modelos**

Responsável pelo ciclo de vida dos modelos de Inteligência Artificial.

Principais responsabilidades:

- Disponibilizar o catálogo de modelos.
- Identificar modelos instalados.
- Realizar downloads.
- Validar arquivos baixados.
- Controlar o modelo ativo.
- Permitir a seleção de modelos disponíveis.

O gerenciamento de modelos GGUF é independente do serviço de reconhecimento OCR.

---

## 3. Inicialização da Aplicação

O processo de inicialização começa pelo ponto de entrada da aplicação.

O módulo principal prepara o ambiente gráfico e inicializa os componentes necessários para disponibilizar o leitor de PDF.

### 3.1 Fluxo de inicialização

1. O usuário executa a aplicação.
2. O módulo principal inicializa o ambiente Qt.
3. A aplicação configura a janela principal.
4. O visualizador PDF.js é carregado no Qt WebEngine.
5. O QWebChannel estabelece a comunicação entre Python e JavaScript.
6. Os serviços necessários são inicializados.
7. Os workers de processamento são preparados.
8. O gerenciamento de modelos verifica os modelos disponíveis.
9. A interface fica disponível para utilização.

### 3.2 Responsabilidades da inicialização

A inicialização deve evitar carregar desnecessariamente componentes pesados.

O modelo de Inteligência Artificial não precisa ser carregado durante a abertura da interface. Seu carregamento deve ocorrer conforme a necessidade de utilização da tradução.

O serviço OCR também não executa o reconhecimento de documentos automaticamente durante a inicialização. O processamento é solicitado somente quando necessário, evitando operações desnecessárias.

Essa abordagem reduz o tempo de inicialização e evita consumo desnecessário de memória e processamento.

---

## 4. Integração entre PySide6 e PDF.js

O visualizador de documentos utiliza PDF.js para renderizar os arquivos PDF dentro da aplicação desktop.

O PDF.js é executado em um componente Qt WebEngine, permitindo utilizar recursos de HTML, CSS e JavaScript para exibição e interação com os documentos.

### 4.1 Responsabilidades do PDF.js

- Carregar documentos PDF.
- Renderizar páginas.
- Permitir navegação entre páginas.
- Disponibilizar seleção de texto.
- Preservar a interação com o documento.
- Identificar o texto selecionado pelo usuário.
- Identificar solicitações de tradução de páginas.

### 4.2 Comunicação com Python

A comunicação entre o JavaScript e o Python é realizada utilizando QWebChannel.

O QWebChannel disponibiliza uma ponte de comunicação entre os dois ambientes.

O JavaScript identifica o texto selecionado e encaminha essa informação para o componente Python responsável pela integração.

O Python recebe o conteúdo e disponibiliza o texto para os componentes responsáveis pela tradução.

O mesmo mecanismo é utilizado para solicitar o reconhecimento OCR quando uma página não possui conteúdo textual nativo disponível.

### 4.3 Fluxo de comunicação

1. O usuário seleciona um trecho do PDF ou solicita a tradução de uma página.
2. O JavaScript identifica a ação.
3. O texto selecionado ou a solicitação de OCR é encaminhado pelo QWebChannel.
4. O Python recebe a informação.
5. A aplicação direciona a solicitação ao serviço correspondente.
6. O resultado é encaminhado à interface para apresentação.

Essa separação permite que o visualizador continue responsável pela leitura e interação com o documento, enquanto o Python controla as operações da aplicação.

---

## 5. Sistema de Tradução

O sistema de tradução utiliza modelos de linguagem executados localmente por meio de llama-cpp-python.

A tradução é realizada a partir do texto selecionado pelo usuário ou do conteúdo textual extraído de uma página, sem necessidade de enviar o conteúdo para servidores externos.

### 5.1 Serviço de tradução

O serviço de tradução centraliza a comunicação entre a aplicação e o mecanismo de inferência.

Suas responsabilidades incluem:

- Receber o texto original.
- Verificar a disponibilidade do modelo.
- Preparar o prompt.
- Executar a inferência.
- Processar a resposta.
- Retornar a tradução.

O serviço também deve tratar erros relacionados ao carregamento do modelo e à geração de texto.

O serviço de tradução recebe texto puro e não depende diretamente da origem desse conteúdo. Dessa forma, pode processar tanto textos extraídos diretamente do PDF quanto textos reconhecidos pelo OCR.

### 5.2 Processamento local

Os modelos são armazenados no formato GGUF e executados utilizando llama-cpp-python.

O processamento ocorre diretamente na máquina do usuário.

Essa abordagem proporciona:

- Maior privacidade.
- Independência de conexão com a internet durante a tradução.
- Ausência de custos por requisição a serviços externos.
- Controle sobre os modelos utilizados.

A conexão com a internet pode ser necessária para baixar novos modelos ou atualizar recursos que dependam de fontes externas.

### 5.3 Configuração de inferência

A configuração de inferência considera as limitações de hardware das máquinas que utilizarão a aplicação.

Os parâmetros devem equilibrar qualidade da tradução, consumo de memória e tempo de processamento.

Parâmetros utilizados nos testes:

| Parâmetro | Valor |
|---|---|
| n_ctx | 1024 |
| n_threads | 2 |
| n_batch | 128 |
| use_mmap | True |
| use_mlock | False |

Os valores podem ser ajustados conforme o modelo e os recursos disponíveis.

### 5.4 Modelos utilizados

O projeto possui suporte a modelos GGUF.

Entre os modelos utilizados durante o desenvolvimento estão:

- Qwen2.5-0.5B-Instruct-Q4_K_M.
- Qwen3-0.6B-Instruct-Q4_K_M.

O modelo Instruct é utilizado para as tarefas de tradução, por apresentar comportamento adequado para instruções direcionadas.

A arquitetura deve permitir a inclusão de novos modelos sem exigir alterações estruturais no restante da aplicação.

---

## 6. Sistema de Reconhecimento OCR

O sistema OCR permite reconhecer textos presentes em páginas digitalizadas ou imagens incorporadas aos documentos PDF.

O reconhecimento é realizado localmente utilizando ferramentas do Poppler e o Tesseract OCR.

O OCR e a tradução são processos independentes: o primeiro transforma conteúdo presente em imagens em texto; o segundo utiliza modelos GGUF para traduzir esse conteúdo.

### 6.1 Serviço OCR

O módulo `app/pdf/ocr_service.py` centraliza as operações de extração e reconhecimento de texto.

Suas responsabilidades incluem:

- Verificar a existência das ferramentas externas necessárias.
- Validar o arquivo PDF e o número da página.
- Tentar extrair texto nativo antes de executar OCR.
- Extrair imagens incorporadas ao PDF utilizando Poppler.
- Executar o Tesseract para reconhecimento de caracteres.
- Utilizar a renderização da página como alternativa quando necessário.
- Organizar o texto reconhecido em palavras, linhas e parágrafos.
- Gerenciar arquivos temporários durante o processamento.

O serviço prioriza a extração de imagens incorporadas ao documento. Quando não consegue obter texto por esse caminho, pode recorrer à renderização da página para executar o reconhecimento.

### 6.2 Dependências externas

O reconhecimento OCR utiliza ferramentas externas:

| Ferramenta | Responsabilidade |
|---|---|
| `pdftotext` | Extração de texto nativo |
| `pdfimages` | Extração de imagens incorporadas |
| `pdftoppm` | Renderização de páginas |
| `pdfinfo` | Consulta de informações do PDF |
| `tesseract` | Reconhecimento óptico de caracteres |

Os idiomas configurados inicialmente são português (`por`) e inglês (`eng`).

Essas ferramentas são dependências de sistema e não fazem parte das dependências Python definidas em `requirements.txt`.

### 6.3 Reconhecimento estruturado

Além do texto reconhecido, o serviço possui suporte à extração de informações estruturadas por meio da saída TSV do Tesseract.

Essas informações podem incluir:

- Texto de cada palavra.
- Coordenadas de cada palavra na imagem.
- Largura e altura das regiões reconhecidas.
- Confiança do reconhecimento.
- Identificação de blocos, parágrafos e linhas.

O serviço organiza os resultados em palavras, linhas e parágrafos.

Essa estrutura permite futuras melhorias relacionadas à localização do texto reconhecido e à criação de uma camada OCR sobre o documento.

### 6.4 Processamento por página

O OCR é executado sob demanda, por página.

A aplicação não inicia automaticamente o reconhecimento de todas as páginas do documento.

Essa estratégia reduz o consumo de recursos e permite que o usuário solicite o processamento somente das páginas necessárias.

### 6.5 Arquivos temporários

Durante o reconhecimento, o serviço pode extrair imagens ou gerar arquivos intermediários para processamento.

Esses arquivos são mantidos em diretórios temporários e removidos automaticamente ao término da operação.

O objetivo é evitar o acúmulo de arquivos desnecessários no sistema do usuário.

---

## 7. Processamento Assíncrono

A execução de modelos de linguagem e o reconhecimento OCR podem consumir recursos computacionais e apresentar tempos de resposta relativamente elevados.

Por esse motivo, operações demoradas não devem bloquear a interface gráfica.

A aplicação utiliza processamento em segundo plano para operações que podem levar tempo, especialmente:

- Tradução de textos.
- Carregamento de modelos.
- Download de modelos.
- Operações de validação de arquivos.
- Reconhecimento OCR de páginas.

### 7.1 Objetivos

- Manter a interface responsiva.
- Evitar congelamentos durante a inferência.
- Evitar bloqueios durante o reconhecimento OCR.
- Permitir a atualização dos estados de processamento.
- Retornar resultados à interface por mecanismos seguros de comunicação entre threads.

### 7.2 Processamento da tradução

O processamento de tradução utiliza um worker independente para executar operações relacionadas à inferência.

Fluxo:

1. O usuário solicita uma tradução.
2. A interface encaminha o texto ao serviço responsável.
3. O processamento é iniciado em segundo plano.
4. O modelo realiza a inferência.
5. O resultado é retornado pelo mecanismo de comunicação entre threads.
6. A interface recebe a tradução.
7. O resultado é apresentado ao usuário.

### 7.3 Processamento do OCR

O reconhecimento OCR utiliza o módulo `app/pdf/ocr_worker.py`, executado em uma thread independente.

O worker recebe a solicitação de reconhecimento, executa o serviço OCR e retorna o resultado à janela principal.

Fluxo:

1. A janela principal recebe uma solicitação de OCR.
2. A solicitação é encaminhada ao worker OCR.
3. O serviço realiza a extração e o reconhecimento do texto.
4. O worker emite o resultado ou uma mensagem de erro.
5. A janela principal recebe a resposta.
6. O texto reconhecido é encaminhado ao fluxo de tradução de páginas.

O processamento OCR permanece separado do worker de tradução, evitando misturar responsabilidades e permitindo que cada operação tenha seu próprio ciclo de execução.

---

## 8. Gerenciamento de Modelos

O gerenciamento de modelos é um componente independente da aplicação, responsável por controlar os modelos de Inteligência Artificial disponíveis.

O objetivo é permitir que o usuário instale, selecione e utilize modelos sem precisar recorrer a gerenciadores externos.

### 8.1 Catálogo de modelos

O catálogo centraliza as informações dos modelos disponibilizados pela aplicação.

As informações podem incluir:

- Nome do modelo.
- Identificador.
- Descrição.
- Arquitetura.
- Quantização.
- Tamanho aproximado.
- Origem do download.
- Informações necessárias para validação.

A separação entre catálogo e gerenciamento permite adicionar novos modelos sem modificar a lógica principal de tradução.

### 8.2 Identificação dos modelos instalados

O gerenciador verifica os arquivos disponíveis no diretório de modelos.

A partir dessa verificação, identifica quais modelos estão instalados e disponíveis para utilização.

A identificação deve considerar os arquivos esperados e as informações definidas no catálogo.

### 8.3 Download de modelos

O gerenciamento de downloads é responsável por obter os arquivos GGUF a partir das fontes definidas no catálogo.

O processo deve:

1. Identificar o modelo solicitado.
2. Obter sua origem de download.
3. Iniciar o download.
4. Acompanhar o progresso.
5. Salvar o arquivo no local definido.
6. Validar a integridade do arquivo.
7. Disponibilizar o modelo para utilização.

Operações de download devem ocorrer em segundo plano.

### 8.4 Ativação de modelos

A ativação determina qual modelo será utilizado pelo serviço de tradução.

O gerenciamento deve garantir que o modelo selecionado esteja instalado e disponível antes de iniciar seu carregamento.

Quando necessário, o modelo anterior deve ser liberado antes da disponibilização do novo modelo.

### 8.5 Interface de gerenciamento

A interface de gerenciamento permite ao usuário:

- Visualizar os modelos disponíveis.
- Identificar modelos instalados.
- Consultar informações dos modelos.
- Baixar modelos.
- Acompanhar downloads.
- Selecionar o modelo desejado.

A interface não deve executar diretamente operações de inferência. Sua responsabilidade é interagir com o gerenciador de modelos.

---

## 9. Fluxo Completo de Tradução

O fluxo abaixo representa a comunicação entre os principais componentes durante uma tradução.

### 9.1 Tradução de texto selecionado

**Etapa 1 — Seleção**

O usuário seleciona um parágrafo ou trecho de texto no documento PDF.

**Etapa 2 — Captura**

O PDF.js identifica o conteúdo selecionado e encaminha o texto ao Python por meio do QWebChannel.

**Etapa 3 — Solicitação**

O usuário aciona a opção de tradução disponibilizada pela aplicação.

**Etapa 4 — Serviço de tradução**

O serviço recebe o conteúdo original e verifica a disponibilidade do modelo ativo.

**Etapa 5 — Inferência**

O texto é processado pelo modelo local utilizando llama-cpp-python.

**Etapa 6 — Retorno**

O resultado da inferência é encaminhado ao serviço de tradução.

**Etapa 7 — Apresentação**

A interface recebe o resultado e apresenta a tradução em seu componente de exibição.

### 9.2 Tradução de página com OCR

Quando o usuário solicita a tradução de uma página, a aplicação verifica se existe conteúdo textual nativo disponível.

Se não houver texto nativo, o reconhecimento OCR é solicitado.

O fluxo é:

1. O usuário solicita a tradução da página atual.
2. O PDF.js tenta obter o conteúdo textual nativo.
3. Se houver texto nativo, o fluxo de tradução existente é utilizado.
4. Se não houver texto nativo, o JavaScript solicita OCR à aplicação Python.
5. O serviço OCR tenta extrair as imagens incorporadas à página.
6. O Tesseract reconhece o texto nas imagens.
7. Se necessário, o serviço utiliza a renderização da página como alternativa.
8. O worker retorna o texto reconhecido à janela principal.
9. A janela principal encaminha o conteúdo ao fluxo de tradução existente.
10. A tradução é apresentada ao usuário.

### 9.3 Representação simplificada

**Fluxo de tradução com texto nativo:**

```text
              USUÁRIO
                 |
                 v
          SELEÇÃO NO PDF
                 |
                 v
              PDF.js
                 |
                 v
            QWebChannel
                 |
                 v
          INTEGRAÇÃO PYTHON
                 |
                 v
        SERVIÇO DE TRADUÇÃO
                 |
                 v
          LLAMA-CPP-PYTHON
                 |
                 v
          MODELO GGUF LOCAL
                 |
                 v
         RESULTADO DA TRADUÇÃO
                 |
                 v
          INTERFACE PYTHON
                 |
                 v
          EXIBIÇÃO DO TEXTO
```

**Fluxo de OCR e tradução de página:**

```text
              USUÁRIO
                 |
                 v
       SOLICITA TRADUÇÃO DA PÁGINA
                 |
                 v
              PDF.js
                 |
                 v
       VERIFICA TEXTO NATIVO
                 |
          +------+------+
          |             |
          v             v
     TEXTO NATIVO    SEM TEXTO
          |             |
          |             v
          |        QWebChannel
          |             |
          |             v
          |        OCR WORKER
          |             |
          |             v
          |        OCR SERVICE
          |             |
          |        +----+----+
          |        |         |
          |        v         v
          |    PDFIMAGES   PDFTOPPM
          |        |         |
          |        v         v
          |      TESSERACT OCR
          |             |
          +------+------+
                 |
                 v
          TEXTO EXTRAÍDO
                 |
                 v
        SERVIÇO DE TRADUÇÃO
                 |
                 v
          LLAMA-CPP-PYTHON
                 |
                 v
          MODELO GGUF LOCAL
                 |
                 v
         RESULTADO DA TRADUÇÃO
                 |
                 v
          INTERFACE PYTHON
                 |
                 v
          EXIBIÇÃO DO TEXTO
```

---

## 10. Persistência e Armazenamento

A aplicação utiliza arquivos locais para armazenar os modelos de Inteligência Artificial e os recursos necessários para seu funcionamento.

### 10.1 Modelos

Os modelos são arquivos GGUF armazenados localmente.

Durante o desenvolvimento, os modelos podem ser mantidos no diretório:

```text
models/
```

A estrutura definitiva de armazenamento utiliza um diretório de dados do usuário, evitando que os modelos precisem ficar dentro do diretório de instalação da aplicação.

O diretório definido para armazenamento é:

```text
~/.local/share/pdf-translator/
```

### 10.2 Configurações

As configurações da aplicação devem ser mantidas separadas dos arquivos de execução e dos modelos.

O diretório destinado às configurações é:

```text
~/.config/pdf-translator/
```

Essa separação facilita futuras alterações, atualizações e manutenção.

### 10.3 Documentos PDF

Os documentos PDF são carregados pelo usuário e apresentados pelo visualizador.

A aplicação não precisa armazenar permanentemente cópias dos documentos para executar o processo de tradução de textos selecionados ou o reconhecimento OCR.

Os arquivos intermediários utilizados pelo OCR são temporários e removidos ao término do processamento.

---

## 11. Organização dos Componentes

A organização modular do projeto permite separar as funcionalidades e reduzir o acoplamento entre os componentes.

A estrutura lógica considera os seguintes módulos:

| Componente | Responsabilidade |
|---|---|
| `app.main` | Inicialização da aplicação |
| `app.ai` | Funcionalidades de Inteligência Artificial |
| `app.ai.model_manager` | Gerenciamento dos modelos |
| `app.ai.model_catalog` | Catálogo de modelos |
| `app.ai.translation_service` | Serviço de tradução |
| `app.interface` | Componentes da interface gráfica |
| `app.interface.main_window` | Janela principal e coordenação dos componentes |
| `app.interface.model_manager_window` | Interface de gerenciamento de modelos |
| `app.pdf.bridge` | Comunicação entre PDF.js e Python |
| `app.pdf.ocr_service` | Extração e reconhecimento OCR |
| `app.pdf.ocr_worker` | Execução assíncrona do OCR |
| `resources/pdfjs/web/translator-bridge.js` | Integração JavaScript com a aplicação |
| PDF.js | Renderização e interação com documentos |
| QWebChannel | Comunicação Python/JavaScript |

A organização física dos arquivos pode evoluir durante o desenvolvimento, desde que as responsabilidades dos componentes permaneçam bem definidas.

---

## 12. Tratamento de Erros

A aplicação deve tratar falhas de maneira controlada, evitando encerramentos inesperados.

Os principais cenários considerados são:

- Arquivo PDF inválido ou indisponível.
- Falha no carregamento do PDF.js.
- Falha na comunicação pelo QWebChannel.
- Ausência de modelo instalado.
- Falha no carregamento do modelo.
- Arquivo GGUF inválido ou incompleto.
- Falha durante o download.
- Erro durante a inferência.
- Texto selecionado vazio.
- Falta de memória durante o processamento.
- Ausência de ferramentas externas necessárias ao OCR.
- Falha na extração de imagens incorporadas.
- Falha na renderização da página.
- Falha durante o reconhecimento pelo Tesseract.
- Ausência de texto reconhecível na página.
- Erro durante a execução do worker OCR.

Sempre que possível, os erros devem ser apresentados ao usuário por meio da interface gráfica, mantendo informações técnicas disponíveis para diagnóstico.

---

## 13. Segurança e Privacidade

Um dos principais objetivos do projeto é executar as traduções e o reconhecimento OCR localmente.

O conteúdo selecionado pelo usuário ou reconhecido pelo OCR não precisa ser enviado para serviços externos de Inteligência Artificial.

As principais diretrizes são:

- Processar traduções localmente.
- Executar o reconhecimento OCR localmente.
- Não transmitir documentos para servidores externos.
- Não armazenar desnecessariamente os textos traduzidos ou reconhecidos.
- Utilizar fontes confiáveis para download dos modelos.
- Validar arquivos baixados.
- Evitar execução de arquivos externos não confiáveis.
- Remover arquivos temporários utilizados pelo OCR após o processamento.

A comunicação com a internet fica restrita às operações que realmente necessitam dela, como o download de modelos.

---

## 14. Limitações Atuais

A arquitetura atual contempla a tradução de trechos selecionados pelo usuário e a tradução de páginas inteiras, incluindo páginas digitalizadas que necessitam de reconhecimento OCR.

As limitações atuais são:

- O OCR é executado por página e sob demanda.
- A seleção individual de palavras ou trechos reconhecidos pelo OCR diretamente sobre a página ainda não está implementada.
- O OCR encaminha o texto reconhecido ao fluxo de tradução de páginas inteiras.
- Páginas que combinam texto nativo e texto incorporado em imagens podem exigir tratamento adicional para reconhecer todo o conteúdo sem omissões ou duplicações.
- A qualidade do reconhecimento depende da resolução, nitidez, orientação e qualidade das imagens.
- Documentos com layouts complexos, múltiplas colunas ou imagens sobrepostas podem apresentar limitações na ordem de leitura.
- A tradução integral automática de todos os documentos não faz parte do escopo atual.
- A aplicação não realiza tradução de imagens como conteúdo visual independente.
- A sincronização de modelos entre dispositivos não está implementada.

Essas limitações podem ser avaliadas futuramente, sem comprometer a separação atual de responsabilidades.

---

## 15. Evolução da Arquitetura

A arquitetura foi planejada para permitir a evolução gradual do projeto.

Possíveis melhorias incluem:

- Suporte a novos modelos GGUF.
- Configuração avançada dos parâmetros de inferência.
- Melhorias na apresentação das traduções.
- Histórico local de traduções.
- Otimização do consumo de memória.
- Melhor gerenciamento do ciclo de vida dos modelos.
- Suporte a diferentes idiomas de origem e destino.
- Criação de uma camada OCR transparente e selecionável diretamente sobre o PDF.
- Melhorias no reconhecimento de páginas com conteúdo misto.
- Aprimoramento da organização de textos em documentos com layouts complexos.
- Melhorias na distribuição e instalação da aplicação.

A inclusão de novas funcionalidades deve preservar a modularidade e a independência do processamento local.

---

## 16. Considerações Finais

O PDF-Translator utiliza uma arquitetura modular que integra tecnologias desktop, recursos web, reconhecimento óptico de caracteres e Inteligência Artificial executada localmente.

A combinação de PySide6, PDF.js, QWebChannel, Poppler, Tesseract e llama-cpp-python permite construir um leitor de PDF com tradução integrada, incluindo suporte a documentos digitalizados.

A separação entre interface, integração, serviços, reconhecimento OCR e gerenciamento de modelos facilita a manutenção, os testes e a expansão do projeto.

O OCR e a tradução são executados por componentes independentes, permitindo que o texto extraído de diferentes fontes seja encaminhado ao mesmo mecanismo de tradução.

O objetivo principal da arquitetura é oferecer uma aplicação leve, funcional e independente de serviços externos para realizar traduções de documentos PDF em computadores com recursos limitados.