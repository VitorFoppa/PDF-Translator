# PDF Translator

<p align="center">
  <strong>Leitor de PDF com tradução local utilizando inteligência artificial.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/PySide6-6.12.1-41CD52?logo=qt" alt="PySide6">
  <img src="https://img.shields.io/badge/llama.cpp-Inferência%20local-blue" alt="llama.cpp">
  <img src="https://img.shields.io/badge/Modelos-GGUF-orange" alt="GGUF">
  <img src="https://img.shields.io/badge/Plataforma-Linux%20Mint-87CF3E?logo=linuxmint" alt="Linux Mint">
  <img src="https://img.shields.io/badge/Status-Em%20desenvolvimento-yellow" alt="Em desenvolvimento">
</p>

---

## Sobre o projeto

O **PDF Translator** é um aplicativo desktop desenvolvido em Python que combina um leitor de documentos PDF com tradução de trechos selecionados por meio de modelos de inteligência artificial executados localmente.

A proposta é permitir que o usuário leia documentos e traduza palavras, frases ou parágrafos sem precisar copiar o conteúdo para serviços externos ou utilizar ferramentas de IA separadas.

A tradução é processada no próprio computador, utilizando modelos no formato GGUF e o mecanismo de inferência `llama.cpp`.

O projeto prioriza privacidade, simplicidade de utilização e execução em computadores sem GPU dedicada.

## Funcionalidades

### Leitura de documentos

- Abrir arquivos PDF armazenados localmente.
- Visualizar documentos em um leitor integrado.
- Navegar pelas páginas do documento.
- Selecionar textos diretamente no PDF.
- Utilizar o PDF.js integrado aos recursos do aplicativo.

### Tradução com IA local

- Selecionar uma palavra, frase ou parágrafo.
- Abrir o menu de contexto com o botão direito.
- Acionar a opção **Traduzir**.
- Executar a tradução localmente, sem enviar o conteúdo a APIs externas.
- Exibir o texto original e a tradução na interface.
- Consultar o resultado em uma janela flutuante.
- Mover a janela de tradução.
- Copiar o texto traduzido.

O par de idiomas inicial é **Inglês → Português (Brasil)**.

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

As metas iniciais de hardware definidas para o projeto são:

| Memória RAM | Expectativa |
|---|---|
| 2 GB | Não recomendada para uso confortável |
| 4 GB | Uso experimental |
| 8 GB ou mais | Recomendado para os primeiros testes |

**GPU dedicada não é obrigatória.** A inferência pode ser executada utilizando a CPU.

Esses valores são referências preliminares, não requisitos mínimos definitivos. O desempenho depende do sistema operacional, do modelo escolhido e do tamanho do documento.

## Instalação e execução

O PDF Translator pode ser instalado por meio de um pacote `.deb` para sistemas Linux Mint baseados em Ubuntu, ou executado diretamente a partir do código-fonte.

### Instalação pelo pacote `.deb`

O pacote disponibilizado nesta versão é destinado a sistemas Linux Mint 22.3 / Ubuntu 24.04 ou compatíveis, com arquitetura amd64 (x86_64).

1. Baixe o arquivo `PDF-Translator-1.0.0-amd64.deb` na seção de Releases do repositório, quando disponibilizado.
2. Abra um terminal na pasta em que o arquivo foi salvo.
3. Execute:

```bash
sudo apt install ./PDF-Translator-1.0.0-amd64.deb
```

O APT instala o aplicativo e resolve as dependências declaradas pelo pacote.

Após a instalação, abra **PDF Translator** pelo menu de aplicativos do Linux Mint. O programa também pode ser iniciado pelo executável instalado em `/opt/pdf-translator/`.

Os modelos GGUF não são incluídos no pacote `.deb`. Na primeira utilização, abra **Inteligência Artificial → Gerenciador de modelos** para baixar e ativar um modelo compatível. Os modelos são armazenados em `~/.local/share/pdf-translator/models/`, e as configurações em `~/.config/pdf-translator/`.

Para remover o aplicativo:

```bash
sudo apt remove pdf-translator
```

A remoção do pacote não apaga os modelos e as configurações armazenados no diretório pessoal do usuário.

### Execução a partir do código-fonte

As instruções abaixo descrevem como executar o projeto em um ambiente Linux Mint.

### Pré-requisitos

- Linux Mint baseado em Ubuntu.
- Python 3.12.
- `pip` e suporte a ambientes virtuais Python.
- Compilador C/C++ e ferramentas de construção para a instalação do `llama-cpp-python`, caso não exista uma distribuição binária compatível.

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

### 3. Instalar as dependências

```bash
python -m pip install --upgrade pip
python -m pip install PySide6==6.12.1
python -m pip install llama-cpp-python==0.3.38
```

A instalação do `llama-cpp-python` pode exigir compilação nativa, dependendo da plataforma e da disponibilidade de pacotes binários compatíveis.

### 4. Executar o aplicativo

Com o ambiente virtual ativado:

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

## Como utilizar

1. Abra um documento PDF pelo menu **Arquivo → Abrir PDF**.
2. Selecione uma palavra, frase ou parágrafo.
3. Clique com o botão direito sobre o texto selecionado.
4. Escolha **Traduzir**.
5. Aguarde o processamento local.
6. Consulte o resultado no painel de tradução e na janela flutuante.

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
│   │   └── local_server.py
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
│
├── PDF-Translator.spec
│
├── tests/
│   ├── test_instruct.py
│   └── test_translation.py
│
├── requisitos.md
├── requirements.txt
└── README.md
```

Os arquivos dos modelos GGUF não são incluídos no repositório. Eles são armazenados localmente e gerenciados pelo aplicativo.

## Arquitetura resumida

O projeto é organizado em módulos com responsabilidades separadas:

- **Interface:** gerencia a janela principal, os painéis, os menus e as janelas auxiliares.
- **PDF:** integra o PDF.js à aplicação e transmite o texto selecionado para Python.
- **IA:** controla os modelos locais e executa as traduções.
- **Gerenciador de modelos:** administra o catálogo, os downloads, a validação e a ativação.
- **Workers:** executam operações demoradas em threads separadas para manter a interface responsiva.

O PDF.js é servido por um servidor HTTP local. O QWebChannel permite a comunicação entre o leitor JavaScript e a aplicação Python.

## Limitações atuais

O escopo inicial do projeto possui as seguintes limitações:

- Tradução disponível inicialmente para Inglês → Português (Brasil).
- Os PDFs precisam conter uma camada de texto selecionável.
- Documentos digitalizados que dependem de OCR não são suportados.
- Não há tradução integral automática de documentos.
- Não há geração de um novo PDF traduzido.
- Não são utilizados serviços de tradução em nuvem.
- A qualidade da tradução depende do modelo selecionado.
- O catálogo de modelos é local e estático nesta versão.
- O pacote `.deb` atual é destinado a sistemas Linux Mint 22.3 / Ubuntu 24.04 ou compatíveis, em arquitetura amd64.
- A instalação pelo pacote `.deb` não inclui os modelos GGUF; eles precisam ser baixados pelo gerenciador integrado.

## Documentação

| Documento | Descrição |
|---|---|
| [Requisitos](requisitos.md) | Requisitos funcionais e não funcionais do projeto |
| [Instalação](docs/INSTALACAO.md) | Instruções detalhadas de instalação |
| [Arquitetura](docs/ARQUITETURA.md) | Organização dos módulos e comunicação interna |
| [Modelos de IA](docs/MODELOS_IA.md) | Modelos, catálogo, downloads e inferência |

## Testes

O repositório contém scripts para testar a tradução e o desempenho dos modelos.

Com o ambiente virtual ativado, execute:

```bash
python tests/test_translation.py
```

Para executar o teste específico do Qwen3:

```bash
python tests/test_instruct.py
```

Os testes realizam o carregamento do modelo e traduções de exemplos gerais e técnicos.

## Privacidade e funcionamento offline

O texto selecionado no PDF é processado localmente pelo mecanismo de inferência. O projeto não utiliza serviços externos de tradução por API.

O download inicial dos modelos exige conexão com a internet. Depois que o aplicativo, suas dependências e os modelos necessários estiverem disponíveis, a inferência não depende de conexão com a internet.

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
