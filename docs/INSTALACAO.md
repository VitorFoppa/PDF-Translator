# Instalação do PDF Translator

Este documento explica como preparar o ambiente e executar o PDF Translator a partir do código-fonte no Linux Mint.

## 1. Instalação pelo pacote `.deb`

O pacote `PDF-Translator-1.0.0-amd64.deb` está disponível na [Release v1.0.0](https://github.com/VitorFoppa/PDF-Translator/releases/tag/v1.0.0) para sistemas Linux Mint 22.3 / Ubuntu 24.04 ou compatíveis, em arquitetura amd64 (x86_64).

Baixe o pacote e execute, no diretório em que o arquivo foi salvo:

```bash
sudo apt install ./PDF-Translator-1.0.0-amd64.deb
```

Os modelos GGUF não são incluídos no pacote. Eles devem ser baixados pelo gerenciador integrado após abrir o aplicativo.

Para remover:

```bash
sudo apt remove pdf-translator
```

A remoção do pacote não apaga os modelos e as configurações armazenados no diretório pessoal do usuário.

**OCR:** para reconhecer documentos digitalizados, instale também as dependências Poppler e Tesseract descritas na seção seguinte. A disponibilidade dessas ferramentas no pacote depende das dependências declaradas no empacotamento.

## 2. Requisitos

### Sistema operacional

- Linux Mint baseado em Ubuntu 24.04 ou distribuição compatível.
- Arquitetura x86_64.
- Python 3.12.

Outras versões ou distribuições podem exigir ajustes nas dependências.

### Ferramentas de desenvolvimento

A instalação do `llama-cpp-python` pode precisar compilar componentes nativos. Por isso, tenha disponíveis:

- compilador C/C++ (`gcc` e `g++`);
- `CMake`;
- `Ninja`;
- cabeçalhos de desenvolvimento do Python;
- `pip` e `venv`.

No Linux Mint, instale:

```bash
sudo apt update
sudo apt install -y \
    build-essential \
    cmake \
    ninja-build \
    python3-dev \
    python3-venv \
    python3-pip
```

### Dependências de sistema para OCR

O reconhecimento de texto em documentos digitalizados utiliza ferramentas Poppler e Tesseract OCR.

Instale:

```bash
sudo apt install -y \
    poppler-utils \
    tesseract-ocr \
    tesseract-ocr-por \
    tesseract-ocr-eng
```

As ferramentas utilizadas incluem:

- `pdfimages`: extração de imagens incorporadas ao PDF.
- `pdftotext`: extração de texto nativo.
- `pdftoppm`: renderização de páginas para imagens.
- `pdfinfo`: consulta de informações dos documentos.
- `tesseract`: reconhecimento óptico de caracteres.

Verifique a instalação:

```bash
command -v pdfimages
command -v pdftotext
command -v pdftoppm
command -v pdfinfo
command -v tesseract
tesseract --list-langs
```

A lista de idiomas do Tesseract deve conter `por` e `eng`.

## 3. Obter o código-fonte

Clone o repositório:

```bash
git clone https://github.com/VitorFoppa/PDF-Translator.git
cd PDF-Translator
```

Se o repositório já estiver clonado:

```bash
cd ~/Documents/Projetos/Python/PDF-Translator
```

## 4. Criar o ambiente virtual

Crie um ambiente virtual Python:

```bash
python3 -m venv .venv
```

Ative o ambiente:

```bash
source .venv/bin/activate
```

Para sair do ambiente virtual:

```bash
deactivate
```

## 5. Instalar as dependências Python

Com o ambiente virtual ativado, atualize o `pip`:

```bash
python -m pip install --upgrade pip
```

Instale as dependências do projeto:

```bash
python -m pip install -r requirements.txt
```

O `PySide6` fornece a interface gráfica, o Qt WebEngine e o Qt WebChannel. O `llama-cpp-python` integra o mecanismo `llama.cpp` à aplicação Python.

As ferramentas de OCR são dependências de sistema e não são instaladas pelo `pip`.

### Observação sobre a compilação do llama-cpp-python

A instalação do `llama-cpp-python` pode utilizar um pacote binário compatível ou iniciar uma compilação local. Se for necessário compilar, o processo pode levar alguns minutos e consumir recursos do computador.

O projeto utiliza inferência por CPU como caminho de execução. Não é necessário possuir GPU dedicada.

Documentação oficial:

- [llama-cpp-python — instalação](https://github.com/abetlen/llama-cpp-python#installation)
- [PySide6 — documentação](https://doc.qt.io/qtforpython-6/)

## 6. Verificar as dependências

Verifique as bibliotecas Python:

```bash
python -c "from PySide6.QtWidgets import QApplication; print('PySide6: OK')"
python -c "from llama_cpp import Llama; print('llama-cpp-python: OK')"
```

Verifique as ferramentas OCR:

```bash
pdfimages -v
pdftotext -v
pdftoppm -v
pdfinfo -v
tesseract --version
tesseract --list-langs
```

## 7. Executar o aplicativo

Na raiz do repositório e com o ambiente virtual ativado:

```bash
python -m app.main
```

O aplicativo deverá abrir a janela principal do PDF Translator.

## 8. Baixar e ativar um modelo de IA

Os arquivos GGUF não fazem parte do repositório Git. Eles são baixados separadamente pelo gerenciador de modelos integrado.

1. Abra o PDF Translator.
2. Acesse **Inteligência Artificial → Gerenciador de modelos**.
3. Abra a aba **Catálogo**.
4. Selecione um dos modelos disponíveis.
5. Inicie o download.
6. Aguarde o término e a validação SHA-256.
7. Acesse a aba **Instalados**.
8. Selecione o modelo e utilize a opção de ativação.

O aplicativo precisa ter um modelo compatível instalado e carregado para realizar traduções.

## 9. Executar os testes

Os testes disponíveis são scripts Python independentes. Execute-os a partir da raiz do projeto, com o ambiente virtual ativado.

Teste geral do serviço de tradução:

```bash
python tests/test_translation.py
```

Teste específico do Qwen3:

```bash
python tests/test_instruct.py
```

Teste do serviço OCR:

```bash
python tests/test_ocr.py documento.pdf escaneado.pdf
```

O teste de OCR recebe dois caminhos: primeiro um PDF com texto nativo e depois um PDF digitalizado. Os arquivos devem conter o conteúdo esperado pelo teste.

Os testes de tradução carregam o modelo e realizam traduções de exemplos gerais e técnicos. A execução pode consumir memória e CPU durante o carregamento e a inferência.

## 10. Solução de problemas

### O comando `python` não encontra o interpretador esperado

Ative o ambiente virtual:

```bash
source .venv/bin/activate
```

Confira o interpretador:

```bash
which python
python --version
```

O caminho de `python` deve apontar para a pasta `.venv` do projeto.

### Falha ao instalar o llama-cpp-python

Confira se as ferramentas nativas estão disponíveis:

```bash
g++ --version
cmake --version
ninja --version
```

Se alguma ferramenta estiver ausente, instale os pacotes da seção 1. Consulte também a documentação oficial do `llama-cpp-python`.

### O aplicativo abre, mas não realiza traduções

Verifique se:

1. existe um modelo GGUF instalado;
2. há um modelo selecionado como ativo;
3. o carregamento do modelo terminou sem erro;
4. o modelo possui memória suficiente para ser executado no computador.

### O OCR não reconhece o conteúdo

Verifique se:

1. `pdfimages`, `pdftotext`, `pdftoppm` e `pdfinfo` estão disponíveis;
2. `tesseract` está instalado;
3. os idiomas `por` e `eng` aparecem em `tesseract --list-langs`;
4. a página possui qualidade e resolução suficientes;
5. o PDF não possui uma estrutura ou composição que impeça a extração ou renderização adequada.

### O texto não pode ser selecionado no PDF

Documentos com camada de texto nativa permitem selecionar palavras e trechos diretamente no leitor.

Em documentos digitalizados, o aplicativo utiliza OCR local para reconhecer o conteúdo e encaminhá-lo à tradução de páginas inteiras. A seleção individual de palavras e trechos diretamente sobre o texto reconhecido pelo OCR ainda não está implementada.

## 11. Limitações da instalação atual

- A execução a partir do código-fonte é documentada neste arquivo.
- Os modelos GGUF são baixados separadamente.
- O OCR depende das ferramentas Poppler e Tesseract instaladas no sistema.
- O reconhecimento OCR é executado por página, sob demanda.
- A seleção individual de trechos na camada OCR ainda não está disponível.
- Páginas que misturam texto nativo e conteúdo em imagens podem apresentar limitações.
- O projeto ainda está evoluindo; dependências e procedimentos podem mudar.

---

## Referências

- [Repositório PDF Translator](https://github.com/VitorFoppa/PDF-Translator)
- [Documentação do Python](https://docs.python.org/3/)
- [Documentação do PySide6](https://doc.qt.io/qtforpython-6/)
- [Repositório llama-cpp-python](https://github.com/abetlen/llama-cpp-python)
- [Documentação do Tesseract OCR](https://tesseract-ocr.github.io/)
- [Documentação do Poppler](https://poppler.freedesktop.org/)
