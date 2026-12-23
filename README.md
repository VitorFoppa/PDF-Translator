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

O **PDF Translator** é um aplicativo desktop desenvolvido em Python que combina um leitor de documentos PDF com tradução por modelos de inteligência artificial executados localmente.

É possível traduzir textos selecionados ou páginas inteiras sem enviar o conteúdo a serviços externos. O aplicativo também oferece suporte a PDFs digitalizados: o Tesseract reconhece o texto da página e o PDF Translator disponibiliza esse conteúdo em uma camada transparente e selecionável, permitindo selecionar palavras e trechos com o mouse como em um PDF com texto nativo.

A tradução utiliza modelos GGUF executados por `llama.cpp`. O reconhecimento de texto utiliza Tesseract e ferramentas do Poppler. Esses componentes são independentes: o OCR transforma imagens em texto; o modelo de linguagem traduz o texto.

O projeto prioriza privacidade, simplicidade e execução por CPU, inclusive em computadores sem GPU dedicada.

## Funcionalidades

### Leitura de documentos
- Abrir arquivos PDF locais.
- Visualizar documentos em um leitor integrado baseado em PDF.js.
- Navegar entre páginas.
- Selecionar texto nativo diretamente no documento.
- Manter a interação com o visualizador PDF.js integrado ao aplicativo.

### Tradução com IA local
- Traduzir palavras, frases e parágrafos selecionados.
- Abrir o menu de contexto com o botão direito e acionar **Traduzir**.
- Traduzir o conteúdo de uma página inteira.
- Exibir o texto original e a tradução na interface e em uma janela flutuante.
- Mover a janela de tradução e copiar o resultado.
- Executar a inferência localmente, sem enviar o texto a APIs externas.

O par de idiomas inicial é **Inglês → Português (Brasil)**.

### OCR para PDFs digitalizados
- Detectar páginas sem camada de texto nativa.
- Extrair imagens incorporadas ao PDF utilizando Poppler.
- Utilizar a renderização da página como alternativa quando necessário.
- Reconhecer texto com Tesseract em português e inglês.
- Obter palavras, coordenadas, dimensões e informações de agrupamento (linhas e parágrafos) por meio da saída TSV do Tesseract.
- Criar uma camada OCR transparente sobre a página do PDF.js.
- Permitir selecionar palavras e trechos reconhecidos pelo OCR com o mouse.
- Encaminhar a seleção OCR ao mesmo fluxo de tradução utilizado para textos nativos.
- Traduzir páginas digitalizadas inteiras.
- Executar o OCR em worker/thread independente e sob demanda, evitando processar todo o documento antecipadamente.

A camada OCR é uma representação textual auxiliar: ela não altera nem regrava o arquivo PDF original.

### Gerenciador de modelos
- Consultar os modelos disponíveis no catálogo.
- Baixar modelos GGUF e acompanhar o progresso.
- Cancelar downloads.
- Validar a integridade dos arquivos por SHA-256.
- Consultar, ativar e remover modelos instalados.
- Alternar entre modelos sem depender de Ollama, LM Studio ou outro gerenciador externo.

## Tecnologias

| Tecnologia | Aplicação |
|---|---|
| Python 3.12 | Linguagem principal |
| PySide6 | Interface desktop |
| Qt WebEngine | Exibição do leitor PDF |
| Qt WebChannel | Comunicação JavaScript/Python |
| PDF.js | Renderização e interação com PDFs |
| llama.cpp / llama-cpp-python | Inferência local |
| GGUF | Formato dos modelos |
| Poppler | Extração e renderização de PDFs |
| Tesseract OCR | Reconhecimento de caracteres |
| JSON | Configurações locais |

## Modelos de IA

O catálogo inicial inclui:

| Modelo | Quantização | Perfil |
|---|---|---|
| Qwen3 0.6B Instruct | Q4_K_M | Modelo compacto |
| Qwen2.5 0.5B Instruct | Q4_K_M | Modelo compacto |

Somente variantes **Instruct** estão previstas para o fluxo de tradução. Os modelos são baixados separadamente pelo gerenciador integrado; não são incluídos no código-fonte nem no pacote de instalação.

## Requisitos de hardware

A aplicação foi projetada considerando computadores modestos. O desempenho depende do modelo, do tamanho do texto, da memória disponível e do processador.

| Memória RAM | Expectativa |
|---|---|
| 2 GB | Não recomendada para uso confortável |
| 4 GB | Uso experimental |
| 8 GB ou mais | Recomendado para os primeiros testes |

GPU dedicada não é obrigatória. A inferência pode ser executada pela CPU.

## Instalação

### Pacote `.deb`

O pacote `PDF-Translator-1.0.0-amd64.deb` é destinado a Linux Mint 22.3 / Ubuntu 24.04 ou sistemas compatíveis, em arquitetura amd64 (x86_64).

1. Baixe o instalador na [Release v1.0.0](https://github.com/VitorFoppa/PDF-Translator/releases/tag/v1.0.0).
2. Abra um terminal na pasta do download.
3. Execute:

```bash
sudo apt install ./PDF-Translator-1.0.0-amd64.deb
```

Os modelos GGUF são baixados na primeira utilização pelo menu **Inteligência Artificial → Gerenciador de modelos**.

Para utilizar o OCR, instale as dependências de sistema descritas em [docs/INSTALACAO.md](docs/INSTALACAO.md).

Para remover:

```bash
sudo apt remove pdf-translator
```

A remoção do pacote não apaga os modelos e as configurações do diretório pessoal.

### Código-fonte

Consulte [docs/INSTALACAO.md](docs/INSTALACAO.md) para os pré-requisitos e instruções completas. Resumo:

```bash
git clone https://github.com/VitorFoppa/PDF-Translator.git
cd PDF-Translator

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

python -m app.main
```

O OCR também requer Poppler e Tesseract instalados no sistema.

## Como utilizar

### Traduzir texto selecionado

1. Abra um PDF em **Arquivo → Abrir PDF**.
2. Selecione uma palavra, frase ou parágrafo com o mouse.
3. Clique com o botão direito sobre a seleção.
4. Escolha **Traduzir**.
5. Aguarde a inferência local e consulte o resultado.

Esse procedimento funciona com texto nativo e com texto reconhecido pela camada OCR. Em páginas digitalizadas, aguarde o reconhecimento e a preparação da camada selecionável antes de fazer a seleção.

### Traduzir uma página inteira

1. Abra o PDF e navegue até a página desejada.
2. Acione a opção **Traduzir página**.
3. O aplicativo utiliza o texto nativo quando disponível; caso contrário, executa OCR local.
4. Consulte a tradução na interface.

## Estrutura do projeto

```text
PDF-Translator/
├── app/
│   ├── ai/
│   │   ├── model_catalog.py
│   │   ├── model_download_worker.py
│   │   ├── model_manager.py
│   │   ├── translation_service.py
│   │   └── translation_worker.py
│   ├── interface/
│   │   ├── main_window.py
│   │   ├── model_manager_window.py
│   │   └── translation_popup.py
│   ├── pdf/
│   │   ├── bridge.py
│   │   ├── local_server.py
│   │   ├── ocr_service.py
│   │   └── ocr_worker.py
│   └── main.py
├── docs/
│   ├── ARQUITETURA.md
│   ├── INSTALACAO.md
│   └── MODELOS_IA.md
├── resources/
│   ├── icons/
│   └── pdfjs/
│       ├── build/
│       └── web/
│           └── translator-bridge.js
├── tests/
│   ├── test_instruct.py
│   ├── test_translation.py
│   └── test_ocr.py
├── PDF-Translator.spec
├── requirements.txt
├── requisitos.md
└── README.md
```

Os modelos GGUF são armazenados fora do repositório, no diretório de dados do usuário (`~/.local/share/pdf-translator/models`).

## Arquitetura resumida

- **Interface:** janela principal, menus, painéis e janela flutuante de tradução.
- **PDF:** integração com PDF.js e comunicação entre JavaScript e Python.
- **OCR:** extração, renderização e reconhecimento de texto; geração de dados estruturados para a camada selecionável.
- **IA:** carregamento de modelos GGUF e execução das traduções.
- **Gerenciador de modelos:** catálogo, downloads, validação e ativação.
- **Workers:** execução de operações demoradas em threads separadas.

O PDF.js é servido localmente. O QWebChannel conecta o JavaScript do visualizador à aplicação Python.

## Limitações e observações

- O par de idiomas inicial é Inglês → Português (Brasil).
- O OCR é executado por página e sob demanda.
- A qualidade do OCR depende da resolução, nitidez, orientação e qualidade do documento.
- Documentos com layouts complexos, múltiplas colunas ou conteúdo misto (texto nativo e imagens) podem exigir tratamento adicional e apresentar diferenças na ordem de leitura.
- A camada OCR é temporária e destinada à seleção e tradução; o PDF original não é modificado.
- O aplicativo não gera um novo PDF com o conteúdo traduzido.
- A qualidade e a velocidade da tradução dependem do modelo e do hardware.
- O catálogo de modelos é local e estático nesta versão.
- O OCR depende das ferramentas Poppler e Tesseract instaladas no sistema.

## Testes

Execute a partir da raiz do repositório, com o ambiente virtual ativado:

```bash
python tests/test_translation.py
python tests/test_instruct.py
python tests/test_ocr.py documento.pdf escaneado.pdf
```

O teste de OCR recebe primeiro um PDF com texto nativo e depois um PDF digitalizado. Os testes de tradução exigem um modelo compatível instalado. Os testes de OCR exigem Poppler e Tesseract.

## Privacidade e funcionamento offline

A extração, o reconhecimento OCR e a inferência de tradução são realizados localmente. O conteúdo dos documentos não precisa ser enviado a serviços externos.

O download inicial dos modelos exige conexão com a internet. Depois que o aplicativo, suas dependências e os modelos estiverem instalados, o reconhecimento e a tradução podem funcionar sem conexão.

## Documentação

| Documento | Descrição |
|---|---|
| [Requisitos](requisitos.md) | Requisitos funcionais e não funcionais |
| [Instalação](docs/INSTALACAO.md) | Preparação do ambiente e execução |
| [Arquitetura](docs/ARQUITETURA.md) | Componentes, comunicação e fluxos |
| [Modelos de IA](docs/MODELOS_IA.md) | Modelos GGUF, catálogo e inferência |

## Autor

**Vitor Foppa** — [@VitorFoppa](https://github.com/VitorFoppa)

---

<p align="center">Desenvolvido com Python, Qt e inteligência artificial local.</p>
