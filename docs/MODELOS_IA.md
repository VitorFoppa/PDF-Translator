# Modelos de Inteligência Artificial

## 1. Visão geral

O PDF-Translator utiliza modelos de linguagem locais no formato GGUF para traduzir textos sem depender de serviços externos ou APIs em nuvem.

A execução é realizada por `llama.cpp`, integrado à aplicação por meio de `llama-cpp-python`. Os modelos são armazenados localmente e gerenciados pelo próprio aplicativo.

O OCR é independente dos modelos GGUF: utiliza Tesseract e ferramentas Poppler para reconhecer caracteres em páginas digitalizadas. O texto reconhecido, seja em uma página inteira ou em uma seleção feita na camada OCR, é encaminhado ao mesmo serviço de tradução.

## 2. Separação entre OCR e tradução

- **OCR:** converte texto presente em imagens em texto digital, utilizando Tesseract.
- **Tradução:** processa texto por meio de um modelo de linguagem GGUF executado localmente.

Em um PDF digitalizado, o OCR pode gerar texto corrido para tradução de página inteira ou dados estruturados (palavras e coordenadas) para montar uma camada transparente selecionável sobre a página. Quando o usuário seleciona um trecho nessa camada, o texto capturado é enviado ao serviço de tradução.

O Tesseract não utiliza os modelos GGUF e não depende de um modelo de tradução carregado para reconhecer texto.

## 3. Modelos disponíveis

O catálogo inicial contém modelos compactos na variante Instruct.

### 3.1 Qwen2.5 0.5B Instruct

**Arquivo:** `qwen2.5-0.5b-instruct-q4_k_m.gguf`

- Família: Qwen2.5
- Parâmetros: 0.5 bilhão
- Variante: Instruct
- Quantização: Q4_K_M
- Formato: GGUF

Modelo compacto para execução local e tarefas de linguagem natural.

### 3.2 Qwen3 0.6B Instruct

**Arquivo:** `Qwen3-0.6B-Instruct-Q4_K_M.gguf`

- Família: Qwen3
- Parâmetros: 0.6 bilhão
- Variante: Instruct
- Quantização: Q4_K_M
- Formato: GGUF
- Tamanho aproximado: 462 MB

É o modelo utilizado como referência principal nos testes de tradução do projeto.

#### Resultados de desempenho

Os testes foram realizados em um computador com Intel Core i5-2410M, 2 núcleos e 4 threads.

| Teste | Tempo |
|---|---:|
| Tradução geral | 4,92 segundos |
| Tradução agrícola | 2,54 segundos |
| Tradução técnica | 2,44 segundos |
| Média geral | 3,30 segundos |

Configuração utilizada:

| Parâmetro | Valor |
|---|---:|
| `n_ctx` | 1024 |
| `n_threads` | 2 |
| `n_batch` | 128 |
| `use_mmap` | True |
| `use_mlock` | False |

Os tempos são referências do ambiente de desenvolvimento e variam conforme hardware, texto e configurações.

**Importante:** o catálogo deve utilizar as variantes Instruct. O modelo base Qwen3 0.6B (sem Instruct) não é recomendado para o fluxo de tradução deste projeto.

## 4. Formato e quantização

Os modelos utilizam o formato GGUF, adequado à execução local com `llama.cpp`.

A quantização Q4_K_M reduz o tamanho dos arquivos e o consumo de memória em comparação com versões de maior precisão, favorecendo o uso em computadores com recursos limitados.

## 5. Gerenciador de modelos

O aplicativo possui um gerenciador integrado para:
- consultar o catálogo;
- visualizar informações dos modelos;
- identificar modelos instalados;
- baixar arquivos GGUF;
- acompanhar e cancelar downloads;
- validar a integridade por SHA-256;
- ativar e remover modelos;
- selecionar o modelo utilizado na tradução.

Não é necessário instalar Ollama, LM Studio ou outro gerenciador externo.

## 6. Armazenamento

Os modelos não são incluídos no repositório Git nem no pacote `.deb`. Eles são baixados pelo gerenciador e armazenados no diretório de dados do usuário:

```text
~/.local/share/pdf-translator/models/
```

Essa localização mantém os modelos separados dos arquivos da aplicação e permite preservá-los durante atualizações ou remoção do pacote.

## 7. Execução local e privacidade

A inferência ocorre no computador do usuário. Não são necessárias chaves de API ou conexão com serviços de IA externos para traduzir com modelos já instalados.

O download inicial dos modelos requer internet. Depois de instalados, a tradução pode ser executada offline.

O reconhecimento OCR também ocorre localmente, mas utiliza Tesseract e Poppler, não os modelos GGUF.

## 8. Compatibilidade e desempenho

A qualidade e a velocidade dependem de:
- processador e memória RAM;
- tamanho do contexto;
- quantização e arquitetura do modelo;
- extensão e complexidade do texto.

Modelos menores tendem a consumir menos recursos, mas podem apresentar limitações com textos longos, técnicos ou complexos. A escolha deve equilibrar qualidade e desempenho.

## 9. Evolução

A arquitetura permite adicionar modelos GGUF compatíveis, desde que sejam avaliados quanto à qualidade de tradução, compatibilidade com `llama.cpp`, consumo de memória e tempo de processamento.

A inclusão de novos modelos deve preservar a proposta do projeto: tradução local de documentos PDF, com suporte a texto nativo e texto reconhecido por OCR.
