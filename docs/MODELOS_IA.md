# Modelos de Inteligência Artificial

## 1. Visão geral

O PDF-Translator utiliza modelos de linguagem locais no formato GGUF para realizar traduções sem depender de serviços externos ou APIs em nuvem.

A execução dos modelos é realizada por meio do `llama.cpp`, integrado à aplicação através da biblioteca `llama-cpp-python`.

Os modelos são armazenados localmente e gerenciados pelo próprio aplicativo.

O reconhecimento OCR é um componente separado: utiliza Tesseract e ferramentas Poppler, não os modelos GGUF.

## 2. Separação entre OCR e tradução

O reconhecimento de texto e a tradução são etapas independentes dentro da arquitetura do PDF-Translator.

- **OCR:** utiliza o Tesseract para reconhecer caracteres em imagens de documentos digitalizados.
- **Tradução:** utiliza modelos de linguagem GGUF por meio do `llama.cpp`.

O fluxo de processamento de uma página digitalizada é:

1. Verificar se a página possui texto nativo.
2. Se não houver texto nativo, tentar extrair imagens incorporadas ao PDF.
3. Executar OCR local sobre as imagens extraídas.
4. Quando necessário, utilizar a renderização da página como alternativa.
5. Encaminhar o texto reconhecido ao serviço de tradução.
6. Exibir o resultado na interface.

O Tesseract não utiliza os modelos GGUF e não depende do modelo de tradução estar carregado para realizar o reconhecimento.

Da mesma forma, documentos com camada textual nativa podem ser traduzidos sem executar OCR.

## 3. Modelos disponíveis

Atualmente, o projeto possui dois modelos destinados à utilização no sistema.

### 3.1. Qwen2.5 0.5B Instruct

**Arquivo:** `qwen2.5-0.5b-instruct-q4_k_m.gguf`

- Família: Qwen2.5
- Parâmetros: 0.5 bilhão
- Variante: Instruct
- Quantização: Q4_K_M
- Formato: GGUF

É um modelo compacto, projetado para seguir instruções e executar tarefas de linguagem natural.

Sua utilização permite avaliar alternativas leves para execução local em computadores com recursos limitados.

### 3.2. Qwen3 0.6B Instruct

**Arquivo:** `Qwen3-0.6B-Instruct-Q4_K_M.gguf`

- Família: Qwen3
- Parâmetros: 0.6 bilhão
- Variante: Instruct
- Quantização: Q4_K_M
- Formato: GGUF
- Tamanho aproximado: 462 MB

É o modelo utilizado como referência principal para as traduções do projeto.

Foi testado com textos gerais, agrícolas e técnicos, apresentando resultados satisfatórios nos testes realizados.

#### Resultados de desempenho

Os testes foram realizados em um computador com processador Intel Core i5-2410M, 2 núcleos e 4 threads.

| Teste | Tempo |
|---|---:|
| Tradução geral | 4,92 segundos |
| Tradução agrícola | 2,54 segundos |
| Tradução técnica | 2,44 segundos |
| Média geral | 3,30 segundos |

**Configuração utilizada nos testes:**

- Contexto: 1024 tokens.
- Threads: 2.
- Batch: 128.
- Memória mapeada: habilitada.
- Bloqueio de memória: desabilitado.

Os tempos são referências obtidas no ambiente de desenvolvimento e podem variar conforme o hardware, o tamanho do texto e as configurações de execução.

## 4. Formato e quantização

Os modelos utilizados possuem o formato GGUF, desenvolvido para armazenar modelos de linguagem de maneira adequada à execução local.

A quantização Q4_K_M reduz o tamanho dos modelos e o consumo de memória em comparação com versões de maior precisão.

Essa característica é importante para o PDF-Translator, que tem como objetivo funcionar em computadores com recursos de hardware limitados.

## 5. Gerenciamento dos modelos

O PDF-Translator possui um gerenciador interno de modelos.

Suas responsabilidades incluem:

- Identificar os modelos disponíveis.
- Apresentar informações sobre os modelos.
- Permitir o gerenciamento dos arquivos locais.
- Identificar o modelo ativo.
- Carregar o modelo selecionado para utilização na tradução.
- Realizar downloads e validar a integridade dos arquivos.

O gerenciamento é realizado pela própria aplicação, sem exigir a instalação de ferramentas externas para administrar os modelos.

## 6. Armazenamento

Durante o desenvolvimento, os arquivos dos modelos podem estar organizados no diretório:

```text
PDF-Translator/
└── models/
    ├── qwen2.5-0.5b-instruct-q4_k_m.gguf
    └── Qwen3-0.6B-Instruct-Q4_K_M.gguf
```

Na instalação distribuída, o aplicativo utiliza o diretório de dados do usuário configurado pelo gerenciador de modelos.

Os modelos são arquivos binários de grande tamanho e não devem ser incorporados diretamente ao controle de versão do código-fonte.

## 7. Execução local e privacidade

O processamento das traduções ocorre localmente, utilizando os modelos instalados no computador.

Essa abordagem oferece as seguintes vantagens:

- Não exige conexão com serviços de IA externos para traduzir.
- Não depende de chaves de API.
- Permite utilizar os modelos sem custos por requisição.
- Mantém o processamento dos textos no próprio computador.

A disponibilidade de conexão com a internet pode ser necessária para baixar modelos ou obter atualizações, mas não para executar traduções com modelos já instalados.

O OCR também é executado localmente, mas utiliza o Tesseract e ferramentas Poppler, não os modelos GGUF.

## 8. Considerações sobre compatibilidade

A qualidade e a velocidade das traduções dependem de fatores como:

- Arquitetura e desempenho do processador.
- Memória RAM disponível.
- Tamanho do contexto configurado.
- Quantização do modelo.
- Extensão e complexidade do texto.

Modelos menores favorecem o funcionamento em computadores modestos, mas podem apresentar limitações na interpretação de textos longos, técnicos ou complexos.

Por esse motivo, os modelos devem ser avaliados considerando tanto a qualidade da tradução quanto o consumo de recursos.

## 9. Evolução dos modelos

A arquitetura do PDF-Translator permite a inclusão de novos modelos compatíveis com GGUF.

Novos modelos poderão ser incorporados futuramente, desde que sejam avaliados quanto a:

- Compatibilidade com o mecanismo de execução.
- Qualidade das traduções.
- Consumo de memória.
- Tempo de processamento.
- Funcionamento em computadores com hardware limitado.

A inclusão de novos modelos deverá preservar a proposta principal do projeto: oferecer tradução de documentos PDF utilizando inteligência artificial local, de maneira simples e acessível.
