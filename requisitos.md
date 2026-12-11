# PDF Translator --- Documento de Requisitos

**Versão:** 1.0 --- documento inicial\
**Plataforma-alvo:** Linux Mint (distribuições baseadas em Ubuntu)\
**Idioma inicial da interface:** Português (Brasil)\
**Par de idiomas inicial:** Inglês → Português (Brasil)

------------------------------------------------------------------------

## 1. Visão geral

O **PDF Translator** será um aplicativo desktop para Linux Mint que
combina um leitor de PDF com tradução de trechos selecionados por
inteligência artificial executada localmente.

O usuário poderá abrir um PDF, selecionar uma palavra, frase ou
parágrafo e acionar a opção **Traduzir** pelo menu do botão direito. A
tradução será apresentada em uma janela flutuante próxima ao trecho
selecionado. Essa janela poderá ser movida para qualquer posição da
tela.

O aplicativo terá um **gerenciador de IA integrado**. O usuário poderá
pesquisar, baixar, instalar, selecionar, atualizar (quando houver uma
nova versão compatível) e remover modelos de IA sem precisar instalar ou
abrir programas externos como Ollama ou LM Studio.

A proposta prioriza privacidade, funcionamento offline após a instalação
dos componentes necessários, simplicidade de uso e suporte a
computadores modestos, respeitando os limites reais de memória e
processamento.

## 2. Objetivos do projeto

1.  Oferecer leitura de PDFs em uma interface desktop única.
2.  Permitir traduzir rapidamente trechos selecionados sem copiar e
    colar em outro aplicativo.
3.  Executar a tradução localmente, sem enviar o conteúdo do documento a
    serviços externos.
4.  Integrar o gerenciamento dos modelos de IA à própria aplicação.
5.  Permitir que o usuário escolha o modelo de acordo com os recursos do
    computador.
6.  Distribuir o aplicativo de forma simples, preferencialmente por
    pacote `.deb`.
7.  Manter a interface responsiva durante o carregamento do PDF e a
    geração da tradução.

## 3. Escopo da versão 1.0

### 3.1 Funcionalidades incluídas

-   Abrir PDFs armazenados no computador.
-   Exibir e navegar pelas páginas do documento.
-   Selecionar palavras, frases e parágrafos em PDFs que contenham texto
    selecionável.
-   Abrir a opção **Traduzir** pelo menu de contexto do botão direito.
-   Traduzir do inglês para o português brasileiro.
-   Mostrar o resultado em uma janela flutuante próxima à seleção.
-   Permitir mover a janela flutuante.
-   Copiar o texto traduzido.
-   Executar a tradução com um modelo local.
-   Gerenciar modelos de IA pela própria aplicação.
-   Salvar preferências básicas do usuário.
-   Exibir mensagens de erro e de progresso durante operações demoradas.

### 3.2 Fora do escopo inicial

Os itens abaixo poderão ser avaliados para versões futuras:

-   OCR de PDFs digitalizados ou compostos apenas por imagens.
-   Tradução integral e automática de todo o PDF.
-   Geração de um novo PDF já traduzido.
-   Tradução por serviços de nuvem ou APIs externas.
-   Suporte inicial a vários pares de idiomas.
-   Dicionário, glossário e histórico avançado de traduções.
-   Sincronização de modelos ou configurações entre computadores.
-   Treinamento ou ajuste fino de modelos dentro do aplicativo.
-   Aplicativo para Windows, macOS ou dispositivos móveis.

## 4. Requisitos funcionais

  -----------------------------------------------------------------------
  ID                Requisito         Descrição         Prioridade
  ----------------- ----------------- ----------------- -----------------
  RF01              Abrir PDF         O usuário deve    Alta
                                      conseguir         
                                      selecionar e      
                                      abrir um arquivo  
                                      PDF local.        

  RF02              Exibir documento  O aplicativo deve Alta
                                      renderizar as     
                                      páginas do PDF em 
                                      seu leitor        
                                      integrado.        

  RF03              Navegar no PDF    O usuário deve    Alta
                                      conseguir         
                                      avançar, voltar e 
                                      informar uma      
                                      página para       
                                      navegação.        

  RF04              Selecionar texto  O leitor deve     Alta
                                      permitir          
                                      selecionar        
                                      palavras, frases  
                                      e parágrafos      
                                      quando o PDF      
                                      possuir camada de 
                                      texto.            

  RF05              Menu de contexto  Ao clicar com o   Alta
                                      botão direito     
                                      sobre uma         
                                      seleção, o        
                                      aplicativo deve   
                                      apresentar a      
                                      opção             
                                      **Traduzir**.     

  RF06              Traduzir seleção  Ao acionar        Alta
                                      **Traduzir**, o   
                                      aplicativo deve   
                                      enviar o trecho   
                                      selecionado ao    
                                      modelo local      
                                      ativo.            

  RF07              Exibir tradução   O resultado deve  Alta
                                      aparecer em uma   
                                      janela flutuante  
                                      próxima à         
                                      seleção.          

  RF08              Mover janela      O usuário deve    Alta
                                      conseguir         
                                      arrastar e        
                                      reposicionar a    
                                      janela de         
                                      tradução.         

  RF09              Copiar tradução   A janela deve     Média
                                      oferecer uma ação 
                                      para copiar o     
                                      texto traduzido.  

  RF10              Indicar           O aplicativo deve Alta
                    processamento     informar quando   
                                      uma tradução      
                                      estiver sendo     
                                      processada.       

  RF11              Tratar falhas     O aplicativo deve Alta
                                      informar falhas   
                                      de tradução,      
                                      modelo ausente ou 
                                      falta de memória  
                                      de forma          
                                      compreensível.    

  RF12              Configurar idioma A versão inicial  Alta
                                      deve oferecer     
                                      inglês como       
                                      idioma de origem  
                                      e português       
                                      brasileiro como   
                                      destino.          

  RF13              Gerenciador de    O aplicativo deve Alta
                    modelos           possuir uma área  
                                      própria para      
                                      administrar       
                                      modelos de IA.    

  RF14              Listar modelos    O gerenciador     Alta
                                      deve apresentar   
                                      os modelos        
                                      disponíveis, com  
                                      informações de    
                                      tamanho, formato  
                                      e requisitos      
                                      estimados quando  
                                      conhecidos.       

  RF15              Baixar modelo     O usuário deve    Alta
                                      conseguir baixar  
                                      um modelo pela    
                                      interface do      
                                      aplicativo.       

  RF16              Acompanhar        O aplicativo deve Alta
                    download          mostrar o         
                                      progresso do      
                                      download e        
                                      permitir          
                                      cancelá-lo.       

  RF17              Instalar modelo   Após o download,  Alta
                                      o aplicativo deve 
                                      validar e         
                                      registrar o       
                                      modelo para uso.  

  RF18              Selecionar modelo O usuário deve    Alta
                    ativo             conseguir         
                                      escolher qual     
                                      modelo instalado  
                                      será utilizado    
                                      nas traduções.    

  RF19              Remover modelo    O usuário deve    Alta
                                      conseguir remover 
                                      modelos           
                                      instalados e      
                                      liberar espaço em 
                                      disco.            

  RF20              Verificar         O aplicativo deve Alta
                    compatibilidade   estimar se o      
                                      computador possui 
                                      recursos          
                                      suficientes para  
                                      executar o modelo 
                                      e apresentar      
                                      avisos quando     
                                      necessário.       

  RF21              Persistir         O aplicativo deve Média
                    configurações     salvar            
                                      preferências,     
                                      como modelo ativo 
                                      e idioma, para    
                                      reutilizá-las na  
                                      próxima execução. 

  RF22              Funcionar sem     O aplicativo deve Alta
                    modelo instalado  permitir abrir e  
                                      ler PDFs mesmo    
                                      quando nenhum     
                                      modelo estiver    
                                      instalado,        
                                      orientando o      
                                      usuário a         
                                      instalar um       
                                      modelo para       
                                      traduzir.         

  RF23              Gerenciar         O aplicativo deve Alta
                    execução local    iniciar,          
                                      acompanhar e      
                                      encerrar o        
                                      mecanismo de      
                                      inferência local  
                                      sem exigir que o  
                                      usuário opere     
                                      outro programa.   

  RF24              Exibir            O aplicativo deve Média
                    informações do    informar nome,    
                    modelo            versão ou         
                                      identificação,    
                                      tamanho e estado  
                                      de cada modelo    
                                      instalado,        
                                      conforme os       
                                      metadados         
                                      disponíveis.      
  -----------------------------------------------------------------------

## 5. Requisitos não funcionais

  -----------------------------------------------------------------------
  ID                      Requisito               Descrição
  ----------------------- ----------------------- -----------------------
  RNF01                   Plataforma              A primeira versão deve
                                                  ser desenvolvida para
                                                  Linux Mint.

  RNF02                   Distribuição            Deve ser avaliada a
                                                  distribuição por pacote
                                                  `.deb`, com
                                                  dependências declaradas
                                                  corretamente.

  RNF03                   Privacidade             O texto selecionado e o
                                                  conteúdo do PDF não
                                                  devem ser enviados a
                                                  serviços externos para
                                                  tradução.

  RNF04                   Operação offline        Depois que o aplicativo
                                                  e o modelo estiverem
                                                  instalados, a tradução
                                                  deve funcionar sem
                                                  conexão com a internet.

  RNF05                   Interface responsiva    A interface não deve
                                                  congelar durante
                                                  download, carregamento
                                                  de modelo ou geração de
                                                  tradução.

  RNF06                   Uso de memória          O aplicativo deve
                                                  controlar o consumo de
                                                  memória e avisar quando
                                                  um modelo não for
                                                  adequado ao computador.

  RNF07                   Compatibilidade         O aplicativo não deve
                                                  exigir GPU dedicada; a
                                                  execução por CPU deve
                                                  ser possível, embora
                                                  possa ser mais lenta.

  RNF08                   Segurança de arquivos   O aplicativo deve
                                                  validar arquivos
                                                  baixados e evitar
                                                  registrar como
                                                  instalado um modelo
                                                  incompleto ou inválido.

  RNF09                   Manutenibilidade        A aplicação deve ser
                                                  organizada em módulos,
                                                  separando leitor de
                                                  PDF, interface,
                                                  gerenciador de modelos
                                                  e serviço de tradução.

  RNF10                   Usabilidade             As ações principais
                                                  devem ser acessíveis
                                                  sem exigir conhecimento
                                                  técnico sobre modelos
                                                  de IA.

  RNF11                   Confiabilidade          Falhas no mecanismo de
                                                  IA não devem encerrar
                                                  inesperadamente o
                                                  leitor de PDF.

  RNF12                   Armazenamento           Modelos e configurações
                                                  devem ficar em
                                                  diretórios próprios do
                                                  usuário, sem exigir
                                                  privilégios
                                                  administrativos para
                                                  operações rotineiras.

  RNF13                   Transparência           O aplicativo deve
                                                  informar que modelos
                                                  locais podem apresentar
                                                  diferenças de qualidade
                                                  e velocidade.
  -----------------------------------------------------------------------

## 6. Gerenciador de IA integrado

O gerenciador de IA é um módulo central do projeto. Toda a experiência
de gerenciamento deve ocorrer dentro do PDF Translator.

### 6.1 Responsabilidades

-   Apresentar um catálogo de modelos compatíveis.
-   Exibir informações relevantes antes da instalação.
-   Baixar os arquivos do modelo.
-   Exibir progresso e permitir cancelamento.
-   Validar a integridade do arquivo baixado, quando houver checksum
    publicado.
-   Registrar modelos instalados.
-   Permitir selecionar o modelo ativo.
-   Permitir remover modelos.
-   Verificar espaço em disco e estimar requisitos de memória.
-   Controlar o ciclo de vida do mecanismo de inferência local.

### 6.2 Independência de programas externos

O usuário não deverá precisar instalar, configurar ou iniciar Ollama, LM
Studio ou outro gerenciador de modelos.

O aplicativo poderá incorporar ou distribuir os componentes necessários
para executar a inferência local. A implementação deverá avaliar a
integração com **llama.cpp**, utilizando modelos no formato **GGUF**,
como alternativa técnica inicial.

O mecanismo de inferência é uma dependência interna do PDF Translator:
sua execução deve ser iniciada e controlada pelo próprio aplicativo, sem
exigir uma interface ou serviço externo operado pelo usuário.

### 6.3 Catálogo inicial de modelos

Os modelos abaixo são candidatos para testes, não uma garantia de
qualidade de tradução. A disponibilidade de arquivos GGUF, licença,
quantização e desempenho deverá ser verificada antes de incluí-los
oficialmente no catálogo.

  -----------------------------------------------------------------------
  Modelo candidato        Perfil pretendido       Observação
  ----------------------- ----------------------- -----------------------
  Qwen3 0.6B              Muito leve              Candidato para
                                                  computadores com
                                                  recursos limitados; a
                                                  qualidade de tradução
                                                  precisa ser avaliada.

  Qwen3 1.7B              Intermediário           Candidato a equilíbrio
                                                  entre consumo e
                                                  qualidade.

  Qwen3 4B                Mais exigente           Candidato para
                                                  computadores com mais
                                                  memória e capacidade de
                                                  processamento.
  -----------------------------------------------------------------------

Os tamanhos divulgados para os modelos variam conforme a distribuição e
a quantização. O tamanho do arquivo não equivale ao consumo total de RAM
durante a execução. O catálogo deverá apresentar estimativas baseadas em
testes reais.

### 6.4 Regras para instalação e gerenciamento

1.  O pacote principal do aplicativo não deverá incluir todos os modelos
    de IA.
2.  Os modelos serão baixados sob demanda, pela interface do
    gerenciador.
3.  Um download incompleto não poderá ser apresentado como modelo
    instalado.
4.  O usuário deverá ser avisado antes de remover um modelo.
5.  O modelo atualmente em uso não deverá ser removido enquanto estiver
    carregado.
6.  Se o modelo ativo for removido, o aplicativo deverá solicitar a
    escolha de outro modelo ou indicar que não há modelo ativo.
7.  O aplicativo deverá informar o espaço necessário antes do download,
    quando essa informação estiver disponível.
8.  A lista de modelos deverá ser mantida de forma que novos modelos
    possam ser adicionados futuramente sem reescrever o leitor de PDF.

## 7. Requisitos relacionados à tradução

### 7.1 Fluxo principal

1.  O usuário abre um arquivo PDF.
2.  Seleciona uma palavra, frase ou parágrafo.
3.  Clica com o botão direito sobre a seleção.
4.  Escolhe **Traduzir**.
5.  O aplicativo verifica se existe um modelo ativo e disponível.
6.  O texto selecionado é enviado ao mecanismo local de inferência.
7.  A interface apresenta um indicador de processamento.
8.  A tradução aparece em uma janela flutuante próxima à seleção.
9.  O usuário pode ler, mover a janela ou copiar o resultado.

### 7.2 Tratamento de textos longos

Parágrafos muito extensos podem ultrapassar o contexto disponível ou
prejudicar o desempenho do modelo. O aplicativo deverá estabelecer
limites configuráveis e, quando necessário, dividir o texto em trechos
menores, preservando a ordem e evitando cortes no meio de palavras
sempre que possível.

A divisão não deve alterar o sentido do conteúdo de forma intencional. A
qualidade deverá ser avaliada com textos reais.

### 7.3 Qualidade da tradução

Modelos pequenos podem produzir traduções inconsistentes, omitir partes
ou interpretar incorretamente termos técnicos. A versão 1.0 deverá
incluir testes com textos gerais e técnicos, especialmente materiais em
inglês.

O aplicativo deve apresentar a tradução como resultado gerado por IA,
sem afirmar que ela é uma tradução profissional ou certificada.

## 8. Compatibilidade e limitações de hardware

O objetivo é atender computadores modestos, mas não é realista garantir
boa experiência em qualquer máquina.

Metas iniciais para investigação:

-   **2 GB de RAM:** não é uma configuração-alvo viável para garantir o
    funcionamento confortável do aplicativo com inferência local.
-   **4 GB de RAM:** suporte experimental, dependendo do modelo, do
    sistema e do tamanho do PDF.
-   **8 GB de RAM ou mais:** configuração recomendada para os primeiros
    testes de usabilidade.
-   **GPU dedicada:** não obrigatória; a execução por CPU deverá ser
    suportada.

Esses valores são metas preliminares, não requisitos mínimos
definitivos. Antes de publicar a versão 1.0, deverão ser realizados
testes de consumo de RAM, tempo de carregamento e velocidade de tradução
em diferentes computadores.

O aplicativo deverá preferir modelos menores quando os recursos
disponíveis forem limitados e informar ao usuário quando a execução
puder ser lenta ou inviável.

## 9. Tratamento de arquivos PDF

### 9.1 PDFs suportados inicialmente

A versão 1.0 será direcionada a PDFs que contenham uma camada de texto
selecionável.

### 9.2 Limitações conhecidas

-   PDFs digitalizados, nos quais cada página é apenas uma imagem, não
    terão tradução por seleção na primeira versão.
-   Documentos com colunas, tabelas, fórmulas ou diagramação complexa
    podem apresentar seleção de texto fora da ordem visual.
-   PDFs protegidos por senha não serão considerados obrigatórios na
    primeira versão.
-   A qualidade da seleção depende da estrutura interna do próprio
    documento.

O aplicativo deverá apresentar mensagens claras quando não conseguir
obter texto selecionável.

## 10. Arquitetura técnica preliminar

A arquitetura definitiva será escolhida após uma prova de conceito,
principalmente para validar consumo de memória, seleção de texto e
integração com o mecanismo de IA.

  -----------------------------------------------------------------------
  Camada                  Tecnologia candidata    Responsabilidade
  ----------------------- ----------------------- -----------------------
  Aplicativo desktop      Python + PySide6        Janela principal,
                                                  menus, configurações e
                                                  janelas flutuantes.

  Leitor de PDF           PDF.js integrado ou     Renderização do
                          alternativa nativa      documento e seleção de
                                                  texto.

  Integração              QWebChannel, se PDF.js  Enviar o texto
  leitor/aplicação        for adotado             selecionado da camada
                                                  de leitura para o
                                                  Python.

  Inferência local        llama.cpp               Executar os modelos
                                                  localmente, sem serviço
                                                  externo obrigatório.

  Formato dos modelos     GGUF                    Armazenar modelos
                                                  quantizados compatíveis
                                                  com o mecanismo
                                                  escolhido.

  Configurações           JSON                    Persistir preferências
                                                  e informações dos
                                                  modelos instalados.

  Distribuição            Pacote `.deb`           Instalação no Linux
                                                  Mint e distribuições
                                                  compatíveis.
  -----------------------------------------------------------------------

### 10.1 Módulos previstos

-   **Interface principal:** janela, menus, barra de ferramentas e
    navegação.
-   **Leitor PDF:** abertura, renderização, navegação e seleção.
-   **Janela de tradução:** exibição e cópia da tradução.
-   **Gerenciador de IA:** catálogo, downloads, instalação, seleção e
    remoção de modelos.
-   **Serviço de inferência:** comunicação com o mecanismo local e
    controle da geração.
-   **Configurações:** preferências do usuário e modelo ativo.

### 10.2 Armazenamento local sugerido

Os dados da aplicação deverão ficar em diretórios apropriados do
usuário, seguindo as convenções do Linux. Uma estrutura conceitual
seria:

``` text
~/.local/share/pdf-translator/
├── models/
│   ├── qwen3-0.6b/
│   ├── qwen3-1.7b/
│   └── qwen3-4b/
└── logs/

~/.config/pdf-translator/
└── settings.json
```

A estrutura final poderá mudar conforme a implementação. Os modelos não
deverão ser armazenados dentro da pasta de instalação do aplicativo,
pois são arquivos grandes e devem poder ser gerenciados sem reinstalar o
programa.

## 11. Segurança, privacidade e integridade

-   O conteúdo selecionado deverá ser processado localmente.
-   O aplicativo não deverá enviar documentos ou trechos a serviços
    externos de tradução.
-   A conexão com a internet será necessária para baixar modelos e
    atualizações, mas não para traduzir depois que os componentes
    estiverem instalados.
-   Downloads deverão utilizar conexões seguras.
-   Quando o fornecedor publicar checksums, o aplicativo deverá
    verificá-los.
-   O aplicativo deverá informar a origem e a licença dos modelos
    disponíveis.
-   A remoção de um modelo deverá apagar os arquivos correspondentes,
    sem afetar documentos PDF do usuário.
-   Logs não deverão armazenar o conteúdo integral dos textos traduzidos
    por padrão.

## 12. Critérios de aceitação da versão 1.0

A versão será considerada apta para testes de lançamento quando:

1.  O usuário conseguir instalar e iniciar o PDF Translator no Linux
    Mint por um procedimento documentado.
2.  O usuário conseguir abrir e navegar por um PDF com texto
    selecionável.
3.  O usuário conseguir selecionar uma palavra, frase e parágrafo.
4.  A opção **Traduzir** aparecer no menu de contexto da seleção.
5.  A tradução for executada localmente, sem depender de API externa.
6.  O resultado aparecer em uma janela flutuante próxima à seleção.
7.  A janela de tradução puder ser movida e o texto puder ser copiado.
8.  O usuário conseguir baixar e instalar um modelo pelo gerenciador
    integrado.
9.  O usuário conseguir selecionar e remover modelos pela interface.
10. O aplicativo continuar permitindo a leitura de PDFs sem modelo
    instalado.
11. Falhas de download, modelo inválido e falta de memória forem
    comunicadas sem encerrar inesperadamente o leitor.
12. A tradução continuar funcionando sem internet após o download do
    modelo.
13. Os testes documentarem o consumo de memória e o desempenho nos
    computadores avaliados.

## 13. Etapas sugeridas de desenvolvimento

### Etapa 1 --- Prova de conceito do leitor

-   Criar a janela desktop.
-   Abrir e renderizar um PDF.
-   Validar seleção de palavras, frases e parágrafos.
-   Testar o menu de contexto.

### Etapa 2 --- Prova de conceito da IA local

-   Integrar o mecanismo de inferência escolhido.
-   Executar um modelo GGUF local.
-   Testar traduções inglês → português.
-   Medir memória, tempo de carregamento e velocidade de geração.

### Etapa 3 --- Tradução integrada

-   Conectar a seleção do PDF ao serviço de inferência.
-   Criar a janela flutuante.
-   Implementar cópia do resultado e estados de processamento.
-   Tratar textos longos e falhas.

### Etapa 4 --- Gerenciador de IA

-   Criar catálogo de modelos.
-   Implementar download com progresso e cancelamento.
-   Validar arquivos e registrar modelos instalados.
-   Implementar seleção, ativação e remoção.
-   Integrar a verificação de compatibilidade.

### Etapa 5 --- Configurações e estabilidade

-   Persistir preferências.
-   Tratar erros e encerramento do mecanismo de inferência.
-   Testar documentos de diferentes tamanhos e estruturas.
-   Avaliar consumo de recursos em computadores modestos.

### Etapa 6 --- Empacotamento e testes

-   Preparar pacote `.deb`.
-   Documentar instalação, primeiro uso e download do modelo.
-   Testar em instalações limpas do Linux Mint.
-   Revisar licenças e avisos de distribuição das dependências e
    modelos.

## 14. Decisões ainda pendentes

Os pontos abaixo deverão ser definidos durante a prova de conceito,
antes de consolidar a arquitetura:

-   Escolha final entre PDF.js integrado e uma biblioteca nativa de PDF.
-   Forma de incorporar e distribuir o llama.cpp.
-   Modelos e quantizações que farão parte do catálogo oficial.
-   Fonte de download e política de verificação dos modelos.
-   Limites de tamanho de texto e estratégia de divisão de parágrafos.
-   Versões do Linux Mint e arquiteturas de processador oficialmente
    suportadas.
-   Metas mensuráveis de tempo de resposta e consumo máximo de memória.

## 15. Resumo da proposta

O PDF Translator será um leitor de PDF para Linux Mint com tradução por
IA local. O usuário selecionará um trecho do documento e receberá a
tradução em uma janela flutuante, sem precisar alternar entre
aplicativos.

O gerenciamento da inteligência artificial será feito inteiramente
dentro do próprio PDF Translator: o usuário poderá baixar, instalar,
selecionar e remover modelos pela interface. O aplicativo não dependerá
de programas externos como Ollama ou LM Studio.

A prioridade da primeira versão é entregar uma experiência simples e
confiável para PDFs com texto selecionável, inglês → português
brasileiro e modelos locais leves. A compatibilidade com computadores
modestos será validada por testes reais, sem prometer desempenho que
ainda não tenha sido medido.
