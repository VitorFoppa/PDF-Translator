# Arquitetura do PDF-Translator

## 1. Visão Geral

O PDF-Translator é uma aplicação desktop desenvolvida em Python, com interface gráfica baseada em PySide6, destinada à leitura de documentos PDF e à tradução de textos utilizando modelos de Inteligência Artificial executados localmente.

A aplicação integra um visualizador de PDF baseado em PDF.js com um mecanismo de tradução local implementado por meio de `llama-cpp-python`, permitindo que o usuário selecione trechos de um documento e solicite sua tradução sem depender de serviços externos.

A arquitetura foi planejada considerando:

- Execução completamente local da tradução.
- Baixo consumo de recursos computacionais.
- Separação de responsabilidades entre interface, leitura de documentos e inteligência artificial.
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
| CMake | Configuração da compilação de dependências |
| GGUF | Formato dos modelos de linguagem |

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
- Devolver os resultados para a interface.
- Coordenar a interação entre os componentes Python e JavaScript.

**3. Camada de serviços**

Responsável pelas operações principais da aplicação.

Principais responsabilidades:

- Coordenar solicitações de tradução.
- Gerenciar o carregamento dos modelos.
- Controlar o processamento assíncrono.
- Coordenar downloads e operações relacionadas aos modelos.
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

**5. Camada de gerenciamento de modelos**

Responsável pelo ciclo de vida dos modelos de Inteligência Artificial.

Principais responsabilidades:

- Disponibilizar o catálogo de modelos.
- Identificar modelos instalados.
- Realizar downloads.
- Validar arquivos baixados.
- Controlar o modelo ativo.
- Permitir a seleção de modelos disponíveis.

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
7. O gerenciamento de modelos verifica os modelos disponíveis.
8. A interface fica disponível para utilização.

### 3.2 Responsabilidades da inicialização

A inicialização deve evitar carregar desnecessariamente componentes pesados.

O modelo de Inteligência Artificial não precisa ser carregado durante a abertura da interface. Seu carregamento deve ocorrer conforme a necessidade de utilização da tradução.

Essa abordagem reduz o tempo de inicialização e evita consumo desnecessário de memória.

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

### 4.2 Comunicação com Python

A comunicação entre o JavaScript e o Python é realizada utilizando QWebChannel.

O QWebChannel disponibiliza uma ponte de comunicação entre os dois ambientes.

O JavaScript identifica o texto selecionado e encaminha essa informação para o componente Python responsável pela integração.

O Python recebe o conteúdo e disponibiliza o texto para os componentes responsáveis pela tradução.

### 4.3 Fluxo de comunicação

1. O usuário seleciona um trecho do PDF.
2. O JavaScript identifica a seleção.
3. O texto é encaminhado pelo QWebChannel.
4. O Python recebe o conteúdo selecionado.
5. A interface disponibiliza a opção de tradução.
6. O usuário solicita a tradução.
7. A solicitação é encaminhada ao serviço de tradução.

Essa separação permite que o visualizador continue responsável pela leitura do documento, enquanto o Python controla as operações da aplicação.

---

## 5. Sistema de Tradução

O sistema de tradução utiliza modelos de linguagem executados localmente por meio de llama-cpp-python.

A tradução é realizada a partir do texto selecionado pelo usuário, sem necessidade de enviar o conteúdo para servidores externos.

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

## 6. Processamento Assíncrono

A execução de modelos de linguagem pode consumir recursos computacionais e apresentar tempos de resposta relativamente elevados.

Por esse motivo, operações demoradas não devem bloquear a interface gráfica.

A aplicação utiliza processamento em segundo plano para operações que podem levar tempo, especialmente:

- Tradução de textos.
- Carregamento de modelos.
- Download de modelos.
- Operações de validação de arquivos.

### 6.1 Objetivos

- Manter a interface responsiva.
- Evitar congelamentos durante a inferência.
- Permitir a atualização dos estados de processamento.
- Retornar resultados à interface por mecanismos seguros de comunicação entre threads.

### 6.2 Fluxo de tradução assíncrona

1. O usuário solicita uma tradução.
2. A interface encaminha o texto ao serviço responsável.
3. O processamento é iniciado em segundo plano.
4. O modelo realiza a inferência.
5. O resultado é retornado pelo mecanismo de comunicação entre threads.
6. A interface recebe a tradução.
7. O resultado é apresentado ao usuário.

A interface gráfica permanece responsável pela apresentação, enquanto a thread de processamento executa a operação solicitada.

---

## 7. Gerenciamento de Modelos

O gerenciamento de modelos é um componente independente da aplicação, responsável por controlar os modelos de Inteligência Artificial disponíveis.

O objetivo é permitir que o usuário instale, selecione e utilize modelos sem precisar recorrer a gerenciadores externos.

### 7.1 Catálogo de modelos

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

### 7.2 Identificação dos modelos instalados

O gerenciador verifica os arquivos disponíveis no diretório de modelos.

A partir dessa verificação, identifica quais modelos estão instalados e disponíveis para utilização.

A identificação deve considerar os arquivos esperados e as informações definidas no catálogo.

### 7.3 Download de modelos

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

### 7.4 Ativação de modelos

A ativação determina qual modelo será utilizado pelo serviço de tradução.

O gerenciamento deve garantir que o modelo selecionado esteja instalado e disponível antes de iniciar seu carregamento.

Quando necessário, o modelo anterior deve ser liberado antes da disponibilização do novo modelo.

### 7.5 Interface de gerenciamento

A interface de gerenciamento permite ao usuário:

- Visualizar os modelos disponíveis.
- Identificar modelos instalados.
- Consultar informações dos modelos.
- Baixar modelos.
- Acompanhar downloads.
- Selecionar o modelo desejado.

A interface não deve executar diretamente operações de inferência. Sua responsabilidade é interagir com o gerenciador de modelos.

---

## 8. Fluxo Completo de Tradução

O fluxo abaixo representa a comunicação entre os principais componentes durante uma tradução.

### 8.1 Etapas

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

### 8.2 Representação simplificada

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

---

## 9. Persistência e Armazenamento

A aplicação utiliza arquivos locais para armazenar os modelos de Inteligência Artificial e os recursos necessários para seu funcionamento.

### 9.1 Modelos

Os modelos são arquivos GGUF armazenados localmente.

Durante o desenvolvimento, os modelos são mantidos no diretório:

```text
models/
```

A estrutura definitiva de armazenamento deve permitir a utilização de um diretório de dados do usuário, evitando que os modelos precisem ficar dentro do diretório de instalação da aplicação.

O diretório planejado é:

```text
~/.local/share/pdf-translator/
```

### 9.2 Configurações

As configurações da aplicação devem ser mantidas separadas dos arquivos de execução e dos modelos.

Essa separação facilita futuras alterações, atualizações e manutenção.

### 9.3 Documentos PDF

Os documentos PDF são carregados pelo usuário e apresentados pelo visualizador.

A aplicação não precisa armazenar permanentemente cópias dos documentos para executar o processo de tradução de textos selecionados.

---

## 10. Organização dos Componentes

A organização modular do projeto permite separar as funcionalidades e reduzir o acoplamento entre os componentes.

A estrutura lógica considera os seguintes módulos:

| Componente | Responsabilidade |
|---|---|
| `app.main` | Inicialização da aplicação |
| `app.ai` | Funcionalidades de Inteligência Artificial |
| `app.ai.model_manager` | Gerenciamento dos modelos |
| `app.ai.model_catalog` | Catálogo de modelos |
| `app.interface` | Componentes da interface gráfica |
| `app.interface.model_manager_window` | Interface de gerenciamento de modelos |
| `translation_service` | Serviço de tradução |
| PDF.js | Renderização e interação com documentos |
| QWebChannel | Comunicação Python/JavaScript |

A organização física dos arquivos pode evoluir durante o desenvolvimento, desde que as responsabilidades dos componentes permaneçam bem definidas.

---

## 11. Tratamento de Erros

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

Sempre que possível, os erros devem ser apresentados ao usuário por meio da interface gráfica, mantendo informações técnicas disponíveis para diagnóstico.

---

## 12. Segurança e Privacidade

Um dos principais objetivos do projeto é executar as traduções localmente.

O conteúdo selecionado pelo usuário não precisa ser enviado para serviços externos de Inteligência Artificial.

As principais diretrizes são:

- Processar traduções localmente.
- Não transmitir documentos para servidores externos.
- Não armazenar desnecessariamente os textos traduzidos.
- Utilizar fontes confiáveis para download dos modelos.
- Validar arquivos baixados.
- Evitar execução de arquivos externos não confiáveis.

A comunicação com a internet fica restrita às operações que realmente necessitam dela, como o download de modelos.

---

## 13. Limitações Atuais

A arquitetura atual foi desenvolvida com foco na tradução de trechos selecionados pelo usuário.

As seguintes funcionalidades não fazem parte do escopo inicial:

- OCR de documentos digitalizados.
- Tradução integral automática de documentos PDF.
- Tradução de imagens incorporadas aos documentos.
- Processamento de documentos sem camada de texto.
- Sincronização de modelos entre dispositivos.
- Dependência de serviços externos de tradução.

Essas funcionalidades podem ser avaliadas futuramente, sem comprometer a separação atual de responsabilidades.

---

## 14. Evolução da Arquitetura

A arquitetura foi planejada para permitir a evolução gradual do projeto.

Possíveis melhorias incluem:

- Suporte a novos modelos GGUF.
- Configuração avançada dos parâmetros de inferência.
- Melhorias na apresentação das traduções.
- Histórico local de traduções.
- Otimização do consumo de memória.
- Melhor gerenciamento do ciclo de vida dos modelos.
- Suporte a diferentes idiomas de origem e destino.
- Melhorias na distribuição e instalação da aplicação.

A inclusão de novas funcionalidades deve preservar a modularidade e a independência do processamento local.

---

## 15. Considerações Finais

O PDF-Translator utiliza uma arquitetura modular que integra tecnologias desktop, recursos web e Inteligência Artificial executada localmente.

A combinação de PySide6, PDF.js, QWebChannel e llama-cpp-python permite construir um leitor de PDF com tradução integrada, mantendo o processamento sob controle do usuário.

A separação entre interface, integração, serviços e gerenciamento de modelos facilita a manutenção, os testes e a expansão do projeto.

O objetivo principal da arquitetura é oferecer uma aplicação leve, funcional e independente de serviços externos para realizar traduções de documentos PDF em computadores com recursos limitados.