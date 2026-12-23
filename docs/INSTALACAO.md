# Instalação do PDF Translator

Este documento descreve como instalar o aplicativo pelo pacote `.deb` ou executar o código-fonte no Linux Mint.

## 1. Instalação pelo pacote `.deb`

O pacote `PDF-Translator-1.0.0-amd64.deb` está disponível na [Release v1.0.0](https://github.com/VitorFoppa/PDF-Translator/releases/tag/v1.0.0), para Linux Mint 22.3 / Ubuntu 24.04 ou compatíveis, em arquitetura amd64 (x86_64).

No diretório do download, execute:

```bash
sudo apt install ./PDF-Translator-1.0.0-amd64.deb
```

Os modelos GGUF não são incluídos no pacote. Baixe e ative um modelo pelo menu **Inteligência Artificial → Gerenciador de modelos**.

Para utilizar OCR em PDFs digitalizados, instale também as dependências Poppler e Tesseract descritas abaixo, caso não estejam disponíveis no sistema.

Para remover:

```bash
sudo apt remove pdf-translator
```

A remoção do pacote não apaga modelos e configurações armazenados no diretório pessoal.

## 2. Requisitos

- Linux Mint baseado em Ubuntu 24.04 ou distribuição compatível.
- Arquitetura x86_64.
- Python 3.12 para execução pelo código-fonte.
- `pip`, `venv` e cabeçalhos de desenvolvimento do Python.
- Compilador C/C++, CMake e Ninja caso `llama-cpp-python` precise ser compilado localmente.

Instale as ferramentas de desenvolvimento:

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

## 3. Dependências de sistema para OCR

O OCR utiliza Poppler e Tesseract. Instale:

```bash
sudo apt install -y \
    poppler-utils \
    tesseract-ocr \
    tesseract-ocr-por \
    tesseract-ocr-eng
```

Ferramentas utilizadas:

| Ferramenta | Responsabilidade |
|---|---|
| `pdfimages` | Extração de imagens incorporadas |
| `pdftotext` | Extração de texto nativo |
| `pdftoppm` | Renderização de páginas em imagens |
| `pdfinfo` | Consulta de informações do PDF |
| `tesseract` | Reconhecimento óptico de caracteres |

Verifique a instalação:

```bash
command -v pdfimages
command -v pdftotext
command -v pdftoppm
command -v pdfinfo
command -v tesseract
tesseract --list-langs
```

A lista do Tesseract deve conter `por` e `eng`.

## 4. Obter o código-fonte

```bash
git clone https://github.com/VitorFoppa/PDF-Translator.git
cd PDF-Translator
```

Se o repositório já estiver clonado, entre na pasta do projeto.

## 5. Criar o ambiente virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Para sair do ambiente virtual:

```bash
deactivate
```

## 6. Instalar dependências Python

Com o ambiente virtual ativado:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

O PySide6 fornece a interface, o Qt WebEngine e o Qt WebChannel. O `llama-cpp-python` integra o mecanismo `llama.cpp` à aplicação.

As ferramentas Poppler e Tesseract são dependências de sistema e não são instaladas pelo `pip`.

A instalação do `llama-cpp-python` pode utilizar um pacote binário compatível ou compilar componentes nativos. A compilação pode levar alguns minutos e consumir recursos. A configuração documentada utiliza inferência por CPU; GPU dedicada não é obrigatória.

Referências:
- [llama-cpp-python — instalação](https://github.com/abetlen/llama-cpp-python#installation)
- [PySide6 — documentação](https://doc.qt.io/qtforpython-6/)

## 7. Verificar dependências

```bash
python -c "from PySide6.QtWidgets import QApplication; print('PySide6: OK')"
python -c "from llama_cpp import Llama; print('llama-cpp-python: OK')"

pdfimages -v
pdftotext -v
pdftoppm -v
pdfinfo -v
tesseract --version
tesseract --list-langs
```

## 8. Executar o aplicativo

Na raiz do repositório, com o ambiente virtual ativado:

```bash
python -m app.main
```

## 9. Baixar e ativar um modelo

1. Abra o PDF Translator.
2. Acesse **Inteligência Artificial → Gerenciador de modelos**.
3. Abra a aba **Catálogo**.
4. Selecione um modelo disponível e inicie o download.
5. Aguarde a conclusão e a validação SHA-256.
6. Acesse **Instalados** e ative o modelo desejado.

É necessário ter um modelo compatível carregado para realizar traduções. O OCR não depende do modelo GGUF e pode reconhecer texto mesmo antes de um modelo de tradução ser ativado.

## 10. Utilizar OCR e seleção em PDFs digitalizados

1. Abra um PDF digitalizado.
2. Navegue até a página desejada.
3. Aguarde o reconhecimento e a preparação da camada de texto selecionável.
4. Arraste o mouse sobre uma palavra ou trecho reconhecido.
5. Clique com o botão direito e escolha **Traduzir**.

O OCR é solicitado por página, sob demanda. A camada é transparente e não modifica o arquivo PDF original. Também é possível utilizar a opção de tradução de página inteira; nesse caso, o texto reconhecido é enviado ao fluxo de tradução da página.

## 11. Executar testes

Execute a partir da raiz do projeto, com o ambiente virtual ativado:

```bash
python tests/test_translation.py
python tests/test_instruct.py
python tests/test_ocr.py documento.pdf escaneado.pdf
```

O teste de OCR recebe primeiro um PDF com texto nativo e depois um PDF digitalizado. Os arquivos devem conter o conteúdo esperado pelo teste. Os testes de tradução exigem um modelo compatível instalado; os testes de OCR exigem Poppler e Tesseract.

## 12. Solução de problemas

### O interpretador Python não é o esperado

Ative o ambiente virtual e confira:

```bash
source .venv/bin/activate
which python
python --version
```

O caminho deve apontar para `.venv` do projeto.

### Falha ao instalar `llama-cpp-python`

Verifique as ferramentas nativas:

```bash
g++ --version
cmake --version
ninja --version
```

Instale os pacotes de desenvolvimento da seção 2 se alguma ferramenta estiver ausente.

### O aplicativo abre, mas não traduz

Verifique se existe um modelo GGUF instalado, se ele está selecionado como ativo e se o carregamento terminou sem erro.

### O OCR não reconhece o conteúdo

Verifique se:
1. `pdfimages`, `pdftotext`, `pdftoppm` e `pdfinfo` estão disponíveis;
2. `tesseract` está instalado;
3. `por` e `eng` aparecem em `tesseract --list-langs`;
4. a página possui resolução, nitidez e orientação adequadas;
5. o PDF permite extração ou renderização adequada.

### A camada de texto OCR não aparece ou não pode ser selecionada

Aguarde a conclusão do OCR da página. Se o problema persistir, verifique a saída do terminal e confirme se Poppler e Tesseract estão instalados. Páginas com rotação, layouts complexos ou conteúdo misto podem exigir ajustes de reconhecimento e posicionamento.

### A seleção existe, mas a tradução não inicia

Confirme que um modelo GGUF compatível está instalado e ativo. A captura de texto OCR e a tradução são etapas independentes: o OCR pode funcionar sem um modelo de tradução carregado.

## 13. Limitações

- O OCR é executado por página e sob demanda.
- A qualidade do reconhecimento depende do documento de origem.
- Layouts complexos e páginas com texto nativo misturado a imagens podem apresentar limitações.
- A camada OCR é temporária e não altera o PDF.
- A tradução depende de um modelo GGUF instalado e carregado.
- O par de idiomas inicial é Inglês → Português (Brasil).

## Referências

- [Repositório PDF Translator](https://github.com/VitorFoppa/PDF-Translator)
- [Documentação do Python](https://docs.python.org/3/)
- [Documentação do PySide6](https://doc.qt.io/qtforpython-6/)
- [llama-cpp-python](https://github.com/abetlen/llama-cpp-python)
- [Tesseract OCR](https://tesseract-ocr.github.io/)
- [Poppler](https://poppler.freedesktop.org/)
