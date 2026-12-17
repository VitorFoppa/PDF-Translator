# Instalação do PDF Translator

Este documento explica como preparar o ambiente e executar o PDF Translator a partir do código-fonte no Linux Mint.

> **Estado do projeto:** o PDF Translator ainda está em desenvolvimento e não possui instalador `.deb` nem pacote de distribuição. As instruções abaixo são voltadas à execução em ambiente de desenvolvimento.

## 1. Requisitos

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

No Linux Mint, os pacotes podem ser instalados com:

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

A disponibilidade dos pacotes e suas versões depende da versão da distribuição.

## 2. Obter o código-fonte

Clone o repositório:

```bash
git clone https://github.com/VitorFoppa/PDF-Translator.git
cd PDF-Translator
```

Se o repositório já estiver clonado, entre na pasta do projeto:

```bash
cd ~/Documents/Projetos/Python/PDF-Translator
```

## 3. Criar o ambiente virtual

Crie um ambiente virtual Python dentro da pasta do projeto:

```bash
python3 -m venv .venv
```

Ative o ambiente:

```bash
source .venv/bin/activate
```

Quando estiver ativo, o terminal normalmente exibirá `(.venv)` no início da linha.

Para sair do ambiente virtual:

```bash
deactivate
```

## 4. Instalar as dependências Python

Com o ambiente virtual ativado, atualize o `pip`:

```bash
python -m pip install --upgrade pip
```

Instale as dependências utilizadas atualmente pelo projeto:

```bash
python -m pip install PySide6==6.12.1
python -m pip install llama-cpp-python==0.3.38
```

O `PySide6` fornece a interface gráfica, o Qt WebEngine e o Qt WebChannel. O `llama-cpp-python` integra o mecanismo `llama.cpp` à aplicação Python.

### Observação sobre a compilação do llama-cpp-python

A instalação do `llama-cpp-python` pode utilizar um pacote binário compatível ou iniciar uma compilação local. Se for necessário compilar, o processo pode levar alguns minutos e consumir recursos do computador.

O projeto utiliza inferência por CPU como caminho de execução. Não é necessário possuir GPU dedicada.

Se a instalação falhar, confira se as ferramentas de compilação da seção 1 estão instaladas e consulte a documentação oficial do projeto:

- [llama-cpp-python — instalação](https://github.com/abetlen/llama-cpp-python#installation)
- [PySide6 — documentação](https://doc.qt.io/qtforpython-6/)

## 5. Verificar as dependências

Com o ambiente virtual ativado, execute:

```bash
python -c "from PySide6.QtWidgets import QApplication; print('PySide6: OK')"
python -c "from llama_cpp import Llama; print('llama-cpp-python: OK')"
```

Se os dois comandos terminarem sem erro, as bibliotecas Python principais foram importadas corretamente.

## 6. Executar o aplicativo

Na raiz do repositório e com o ambiente virtual ativado:

```bash
python -m app.main
```

O aplicativo deverá abrir a janela principal do PDF Translator.

## 7. Baixar e ativar um modelo de IA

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

## 8. Executar os testes de tradução

Os testes disponíveis são scripts Python independentes. Execute-os a partir da raiz do projeto, com o ambiente virtual ativado e um modelo compatível instalado.

Teste geral do serviço de tradução:

```bash
python tests/test_translation.py
```

Teste específico do Qwen3:

```bash
python tests/test_instruct.py
```

Os testes carregam o modelo e realizam traduções de exemplos gerais e técnicos. A execução pode consumir memória e CPU durante o carregamento e a inferência.

## 9. Solução de problemas

### O comando `python` não encontra o interpretador esperado

Ative o ambiente virtual novamente:

```bash
source .venv/bin/activate
```

Confira o interpretador utilizado:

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

Se alguma ferramenta estiver ausente, instale os pacotes da seção 1. Consulte também a documentação oficial do `llama-cpp-python`, pois a instalação pode variar conforme a versão do Python e a plataforma.

### O aplicativo abre, mas não realiza traduções

Verifique se:

1. existe um modelo GGUF instalado;
2. há um modelo selecionado como ativo;
3. o carregamento do modelo terminou sem erro;
4. o modelo possui memória suficiente para ser executado no computador.

### O texto não pode ser selecionado no PDF

A versão atual é direcionada a documentos que possuem uma camada de texto selecionável. PDFs digitalizados que contêm apenas imagens não têm suporte a OCR nesta versão.

## 10. Limitações da instalação atual

- A execução documentada é feita a partir do código-fonte.
- Ainda não existe instalador `.deb`.
- Os modelos GGUF são baixados separadamente.
- O diretório atual dos modelos é `models/`, dentro do projeto.
- O projeto ainda está evoluindo; dependências e procedimentos podem mudar.

---

## Referências

- [Repositório PDF Translator](https://github.com/VitorFoppa/PDF-Translator)
- [Documentação do Python](https://docs.python.org/3/)
- [Documentação do PySide6](https://doc.qt.io/qtforpython-6/)
- [Repositório llama-cpp-python](https://github.com/abetlen/llama-cpp-python)
