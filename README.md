# PDF Translator

<p align="center">
  <strong>Leitor de PDF com tradução local utilizando inteligência artificial.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/PySide6-6.12.1-41CD52?logo=qt" alt="PySide6">
  <img src="https://img.shields.io/badge/llama.cpp-Inferência%20local-blue" alt="llama.cpp">
  <img src="https://img.shields.io/badge/Modelos-GGUF-orange" alt="GGUF">
  <img src="https://img.shields.io/badge/OCR-Tesseract-blue" alt="Tesseract OCR">
  <img src="https://img.shields.io/badge/Plataforma-Linux%20Mint-87CF3E?logo=linuxmint" alt="Linux Mint">
  <img src="https://img.shields.io/badge/Status-Em%20desenvolvimento-yellow" alt="Em desenvolvimento">
</p>

---

## Sobre o projeto

O **PDF Translator** é um aplicativo desktop desenvolvido em Python que combina um leitor de documentos PDF com tradução utilizando modelos de inteligência artificial executados localmente.

A aplicação permite traduzir textos selecionados e o conteúdo de páginas inteiras sem enviar documentos a serviços externos. Para documentos digitalizados que não possuem camada de texto, o aplicativo utiliza reconhecimento óptico de caracteres (OCR) local para extrair o conteúdo da página e encaminhá-lo ao fluxo de tradução.

A tradução é executada por modelos no formato GGUF utilizando `llama.cpp`. O OCR utiliza ferramentas Poppler e Tesseract.

O projeto prioriza privacidade, simplicidade de utilização e execução em computadores sem GPU dedicada.

## Funcionalidades

### Leitura de documentos

- Abrir arquivos PDF armazenados localmente.
- Visualizar documentos em um leitor integrado baseado em PDF.js.
- Navegar pelas páginas do documento.
- Selecionar textos diretamente em PDFs que possuem camada textual.
- Utilizar o PDF.js integrado aos recursos do aplicativo.

### Tradução com IA local

- Selecionar uma palavra, frase ou parágrafo em PDFs com texto selecionável.
- Abrir o menu de contexto com o botão direito.
- Acionar a opção **Traduzir**.
- Traduzir o conteúdo de páginas inteiras.
- Executar a tradução localmente, sem enviar o conteúdo a APIs externas.
- Exibir o texto original e a tradução na interface.
- Consultar o resultado em uma janela flutuante.
- Mover a janela de tradução.
- Copiar o texto traduzido.

O par de idiomas inicial é **Inglês → Português (Brasil)**.

### Reconhecimento de texto (OCR)

O aplicativo possui um serviço de OCR local para reconhecer texto em páginas digitalizadas.

Funcionalidades implementadas:

- Detectar páginas sem texto nativo.
- Extrair imagens incorporadas ao PDF utilizando Poppler.
- Reconhecer texto com Tesseract OCR.
- Utilizar renderização da página como alternativa quando a extração de imagens não fornece conteúdo reconhecido.
- Reconhecer conteúdo em português e inglês.
- Executar o reconhecimento em uma thread independente.
- Processar páginas sob demanda, em vez de executar OCR automaticamente em todo o documento.
- Encaminhar o texto reconhecido ao fluxo existente de tradução de páginas inteiras.

**Limitação atual:** o texto reconhecido pelo OCR ainda não é apresentado como uma camada transparente selecionável sobre a página. Portanto, a seleção individual de palavras e trechos em páginas digitalizadas permanece planejada.

### Gerenciador de modelos

O aplicativo possui um gerenciador de modelos integrado, com recursos para:

- Consultar os modelos disponíveis no catálogo local.
- Baixar modelos GGUF.
- Acompanhar o progresso dos downloads.
- Cancelar downloads em andamento.
- Validar a integridade dos arquivos por SHA-256.
- Consultar os modelos instalados.
- Ativar e remover modelos.
- Alternar entre modelos disponíveis.

Não é necessário utilizar Ollama, LM Studio ou outro gerenciador externo de modelos.

## Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem principal |
| PySide6 | Interface gráfica desktop |
| Qt WebEngine | Exibição do leitor PDF |
| Qt WebChannel | Comunicação entre JavaScript e Python |
| PDF.js | Renderização e navegação dos documentos |
| llama.cpp | Inferência local dos modelos |
| llama-cpp-python | Integração do llama.cpp com Python |
| GGUF | Formato dos modelos de IA |
| Poppler | Extração de imagens, texto e renderização de PDFs |
| Tesseract OCR | Reconhecimento local de caracteres |
| JSON | Armazenamento das configurações |

## Modelos de inteligência artificial

O catálogo inicial da aplicação contém os seguintes modelos:

| Modelo | Quantização | Perfil |
|---|---|---|
| Qwen3 0.6B Instruct | Q4_K_M | Modelo compacto |
| Qwen2.5 0.5B Instruct | Q4_K_M | Modelo compacto |

Os modelos são baixados separadamente do código-fonte, por meio do gerenciador integrado.

A qualidade e a velocidade podem variar conforme o modelo, o conteúdo traduzido e o hardware disponível.

## Requisitos de hardware

A aplicação foi projetada considerando computadores modestos, mas a execução de modelos de IA localmente exige memória e capacidade de processamento.

| Memória RAM | Expectativa |
|---|---|
| 2 GB | Não recomendada para uso confortável |
| 4 GB | Uso experimental |
| 8 GB ou mais | Recomendado para os primeiros testes |

**GPU dedicada não é obrigatória.** A inferência pode ser executada utilizando a CPU.

Esses valores são referências preliminares, não requisitos mínimos definitivos. O desempenho depende do sistema operacional, do modelo escolhido e do tamanho do documento.

## Instalação e execução

O PDF Translator pode ser instalado pelo pacote `.deb` disponibilizado na release ou executado diretamente a partir do código-fonte.

### Instalação pelo pacote `.deb`

O pacote `PDF-Translator-1.0.0-amd64.deb` é destinado a sistemas Linux Mint 22.3 / Ubuntu 24.04 ou compatíveis, em arquitetura amd64 (x86_64).

1. [Baixe o instalador na Release v1.0.0](https://github.com/VitorFoppa/PDF-Translator/releases/tag/v1.0.0).
2. Abra um terminal na pasta em que o arquivo foi salvo.
3. Execute:

```bash
sudo apt install ./PDF-Translator-1.0.0-amd64.deb
```

Os modelos GGUF não são incluídos no pacote. Na primeira utilização, abra **Inteligência Artificial → Gerenciador de modelos** para baixar e ativar um modelo compatível.

Para utilizar o OCR em documentos digitalizados, instale também as dependências de sistema descritas na seção **Dependências de sistema para OCR** abaixo, caso ainda não estejam disponíveis.

Para remover o aplicativo:

```bash
sudo apt remove pdf-translator
```

A remoção do pacote não apaga os modelos e as configurações armazenados no diretório pessoal do usuário.

### Execução a partir do código-fonte

As instruções abaixo descrevem como executar o projeto em um ambiente Linux Mint.

### Dependências de sistema

O OCR utiliza ferramentas externas instaladas no sistema operacional. No Linux Mint, instale:

```bash
sudo apt update
sudo apt install -y \
    poppler-utils \
    tesseract-ocr \
    tesseract-ocr-por \
    tesseract-ocr-eng
```

Verifique as ferramentas:

```bash
command -v pdfimages
command -v pdftotext
command -v pdftoppm
command -v pdfinfo
command -v tesseract
tesseract --list-langs
```

A lista de idiomas do Tesseract deve conter `por` e `eng`.

### Pré-requisitos de desenvolvimento

- Linux Mint baseado em Ubuntu.
- Python 3.12.
- `pip` e suporte a ambientes virtuais Python.
- Compilador C/C++, CMake e Ninja caso a instalação de `llama-cpp-python` precise ser compilada localmente.

### 1. Clonar o repositório

```bash
git clone https://github.com/VitorFoppa/PDF-Translator.git
cd PDF-Translator
```

### 2. Criar e ativar o ambiente virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar as dependências Python

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

A instalação de `llama-cpp-python` pode exigir compilação nativa, dependendo da plataforma e da disponibilidade de pacotes binários compatíveis.

### 4. Executar o aplicativo

```bash
python -m app.main
```

### 5. Baixar e ativar um modelo

1. Abra o aplicativo.
2. Acesse **Inteligência Artificial → Gerenciador de modelos**.
3. Entre na aba **Catálogo**.
4. Selecione um modelo disponível.
5. Inicie o download.
6. Aguarde a validação de integridade.
7. Acesse a aba **Instalados** e ative o modelo desejado.

Depois que um modelo estiver carregado, o aplicativo poderá utilizá-lo para realizar traduções.

Para instruções detalhadas, consulte [docs/INSTALACAO.md](docs/INSTALACAO.md).

## Como utilizar

### Traduzir texto selecionado

1. Abra um documento PDF pelo menu **Arquivo → Abrir PDF**.
2. Selecione uma palavra, frase ou parágrafo.
3. Clique com o botão direito sobre o texto selecionado.
4. Escolha **Traduzir**.
5. Aguarde o processamento local.
6. Consulte o resultado na interface e na janela flutuante.

A seleção individual depende da existência de uma camada de texto selecionável no PDF.

### Traduzir uma página inteira

1. Abra o documento PDF.
2. Navegue até a página desejada.
3. Acione a opção de tradução da página.
4. Aguarde a extração do texto ou, quando necessário, o reconhecimento OCR.
5. Consulte o resultado da tradução.

Em páginas digitalizadas sem texto nativo, o aplicativo solicita o OCR local e encaminha o conteúdo reconhecido ao fluxo de tradução de páginas.

A tradução depende de um modelo compatível instalado e carregado.

## Estrutura do projeto

```text
PDF-Translator/
│
├── app/
│   ├── ai/
│   │   ├── model_catalog.py
│   │   ├── model_download_worker.py
│   │   ├── model_manager.py
│   │   ├── translation_service.py
│   │   └── translation_worker.py
│   │
│   ├── interface/
│   │   ├── main_window.py
│   │   ├── model_manager_window.py
│   │   └── translation_popup.py
│   │
│   ├── pdf/
│   │   ├── bridge.py
│   │   ├── local_server.py
│   │   ├── ocr_service.py
│   │   └── ocr_worker.py
│   │
│   ├── services/
│   └── main.py
│
├── docs/
│   ├── ARQUITETURA.md
│   ├── INSTALACAO.md
│   └── MODELOS_IA.md
│
├── models/
│   └── Modelos GGUF locais
│
├── resources/
│   ├── icons/
│   └── pdfjs/
│       ├── build/
│       └── web/
│           └── translator-bridge.js
│
├── PDF-Translator.spec
│
├── tests/
│   ├── test_instruct.py
│   ├── test_translation.py
│   └── test_ocr.py
│
├── requisitos.md
├── requirements.txt
└── README.md
```

Os arquivos dos modelos GGUF não são incluídos no repositório. Eles são armazenados localmente e gerenciados pelo aplicativo.

## Arquitetura resumida

O projeto é organizado em módulos com responsabilidades separadas:

- **Interface:** gerencia a janela principal, os painéis, os menus e as janelas auxiliares.
- **PDF:** integra o PDF.js à aplicação e transmite informações entre o leitor e a aplicação Python.
- **OCR:** identifica páginas sem texto nativo, extrai imagens e executa o reconhecimento de caracteres.
- **IA:** controla os modelos locais e executa as traduções.
- **Gerenciador de modelos:** administra o catálogo, os downloads, a validação e a ativação.
- **Workers:** executam operações demoradas em threads separadas para manter a interface responsiva.

O PDF.js é servido por um servidor HTTP local. O QWebChannel permite a comunicação entre o leitor JavaScript e a aplicação Python.

O OCR utiliza ferramentas Poppler para extrair imagens e informações dos documentos, enquanto o Tesseract realiza o reconhecimento de texto. O conteúdo reconhecido é encaminhado ao mecanismo de tradução de páginas existente.

## Limitações atuais

- Tradução disponível inicialmente para Inglês → Português (Brasil).
- O OCR é executado por página, sob demanda.
- A seleção individual de palavras e trechos na camada OCR ainda não está implementada.
- Páginas que misturam texto nativo e texto incorporado em imagens podem apresentar limitações no reconhecimento completo do conteúdo.
- A qualidade do OCR depende da resolução, qualidade e orientação das imagens.
- Não há geração de um novo PDF traduzido.
- Não são utilizados serviços de tradução ou OCR em nuvem.
- A qualidade da tradução depende do modelo selecionado.
- O catálogo de modelos é local e estático nesta versão.
- O reconhecimento OCR depende das ferramentas Poppler e Tesseract instaladas no sistema.
- Os modelos GGUF precisam ser baixados separadamente.

## Documentação

| Documento | Descrição |
|---|---|
| [Requisitos](requisitos.md) | Requisitos funcionais e não funcionais do projeto |
| [Instalação](docs/INSTALACAO.md) | Instruções de instalação e execução |
| [Arquitetura](docs/ARQUITETURA.md) | Organização dos módulos e comunicação interna |
| [Modelos de IA](docs/MODELOS_IA.md) | Modelos, catálogo, downloads e inferência |

## Testes

O repositório contém scripts para testar os serviços de tradução, o desempenho dos modelos e o reconhecimento OCR.

Teste geral de tradução:

```bash
python tests/test_translation.py
```

Teste específico do Qwen3:

```bash
python tests/test_instruct.py
```

Teste de OCR:

```bash
python tests/test_ocr.py documento.pdf escaneado.pdf
```

O teste de OCR recebe um PDF com texto nativo e outro digitalizado, verificando a extração e o reconhecimento de conteúdo esperado.

Os testes de tradução exigem um modelo compatível instalado. Os testes de OCR exigem Poppler e Tesseract disponíveis no sistema.

## Privacidade e funcionamento offline

O processamento das traduções e o reconhecimento OCR são realizados localmente.

O projeto não utiliza serviços externos de tradução por API ou reconhecimento de texto em nuvem.

O download inicial dos modelos exige conexão com a internet. Depois que o aplicativo, suas dependências e os modelos necessários estiverem disponíveis, a inferência e o reconhecimento OCR não dependem de conexão com a internet.

## Desenvolvimento

Este projeto está em desenvolvimento. As funcionalidades e a documentação serão atualizadas conforme novas etapas forem concluídas.

O documento [requisitos.md](requisitos.md) mantém o planejamento funcional e técnico do projeto.

## Autor

**Vitor Foppa**

- GitHub: [@VitorFoppa](https://github.com/VitorFoppa)

---

<p align="center">
  Desenvolvido com Python, Qt e inteligência artificial local.
</p>
