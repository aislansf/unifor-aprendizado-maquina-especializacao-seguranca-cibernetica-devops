# 00 - Ciência de Dados: A disciplina aprendizado de máquina

Material-fonte: deck do artefato Slides (link em fontes.md). Texto extraído de cada slide, na ordem do deck; o HTML original de cada slide está em artefato-slides/.

## Slide 1 (cover)
- CIÊNCIA DE DADOS - APRENDIZADO DE MÁQUINA
- ESPECIALIZAÇÃO EM SEGURANÇA CIBERNETICA COM FOCO EM DEVOPS
- Aula 00

> Nota do apresentador: Abertura da aula 00. A esfera de pontos representa um conjunto de dados: cada ponto é uma observação, e os pontos em ciano, ligados entre si, são os padrões que vamos aprender a encontrar ao longo do bootcamp.

## Slide 2 (boas-vindas)
- AULA 00
- Bem-vindos e bem-vindas à disciplina de aprendizado de máquina

> Nota do apresentador: Boas-vindas à turma. Momento de quebrar o gelo antes de apresentar a equipe e a disciplina.

## Slide 3 (equipe)
- SOBRE O PROFESSOR
- Quem sou eu?
- Mestre em ciência da computação.
- + 20 anos no mercado de tecnologia.
- Desenvolvedor de soluções transformadoras.
- Engenheiro de IA / Cientista de dados.
- + milhões de vidas transformadas.
- − Burocracia.
- + Rendimento.
- MARCAS E INSTITUIÇÕES COM QUEM JÁ TRABALHEI

> Nota do apresentador: Apresentação do professor: formação, trajetória no mercado de tecnologia e instituições com quem já trabalhou.

## Slide 4 (curso)
- 01
- A disciplina
- Escopo, dedicação, método, ferramentas e cronograma

> Nota do apresentador: Início da parte sobre a disciplina. O gráfico de barras 3D é só ilustrativo: dados tabulares, a matéria-prima do bootcamp.

## Slide 5 (nao-ensina)
- O que a disciplina não vai ensinar?
- 01
- Python no detalhe
- 02
- Estatística e probabilidade
- 03
- Business Intelligence
- 04
- Todos os modelos do Aprendizado de máquina
- 05
- Aplicações em deploy

> Nota do apresentador: Mesma lista do slide original. Explique aqui em que sentido a disciplina não ensina cada tema (por exemplo, se são tratados só como base, sem aprofundamento completo).

## Slide 6 (dedicacao)
- Quanto tempo preciso me dedicar?
- 9h
- por semana
- Aulas presenciais
- 4h
- Preparação para aula
- 2h
- Reuniões de equipe
- 1h
- Atividades
- 1h
- Tirar dúvidas
- 1h

> Nota do apresentador: Dedicação semanal estimada: cerca de 8 horas. As aulas presenciais somam 4 horas por semana.

## Slide 7 (objetivo)
- O que iremos aprender na disciplina?
- Aprender a compreender e operar em (quase) todas as camadas do desenvolvimento de um projeto que envolve ciência de dados, desde o entendimento do problema até a modelagem.
- PONTO DE CHEGADA
- Cientista de dados iniciante

> Nota do apresentador: Objetivo da disciplina: sair do bootcamp como cientista de dados iniciante, capaz de atuar do entendimento do problema até a modelagem.

## Slide 8 (crisp-ciclo)
- O ciclo CRISP-DM
- Da pergunta de negócio à solução em uso
- Escopo da disciplina: etapas 01 a 04
- CRISP-DM = Cross-Industry Standard Process for Data Mining
- 01
- Entendimento do negócio
- O que queremos resolver?
- Entrega: problema e metas definidos
- 02
- Entendimento dos dados
- O que os dados revelam?
- Entrega: diagnóstico dos dados
- 03
- Preparação dos dados
- Como tornar os dados utilizáveis?
- Entrega: base pronta para modelar
- 04
- Modelagem
- Que abordagem resolve o problema?
- Entrega: modelos candidatos
- 05
- Avaliação
- O resultado atende ao negócio?
- Entrega: decisão sobre a solução
- 06
- Implantação
- Como colocar a solução em uso?
- Entrega: solução em uso e monitorada

> Nota do apresentador: Versão detalhada do CRISP-DM: cada etapa traz a pergunta que responde e a entrega. Um orb de energia percorre as setas na ordem do ciclo, de 01 a 06, e cada cartão muda de cor quando o orb passa por ele; ao fim da implantação, o percurso recomeça. Uma volta leva 12 segundos. As setas azuis indicam idas e vindas entre etapas, incluindo a volta da avaliação para o entendimento do negócio quando o resultado não atende. Na disciplina, o projeto vai até a etapa 04, a modelagem.

## Slide 9 (papeis)
- Os principais papéis em um projeto de ciência de dados
- Entendimento de negócio
- Entendimento de dados
- Preparação de dados
- Modelagem
- Avaliação
- Implantação
- Analista de negócio
- principal
- apoio
- apoio
- Analista de dados
- apoio
- principal
- apoio
- Cientista de dados
- principal
- principal
- principal
- Engenheiro de ML / estatístico
- principal
- Engenheiro de dados
- apoio
- principal
- Engenheiro de MLOps
- apoio
- principal

> Nota do apresentador: Leitura da matriz: cada linha é um papel e cada coluna uma etapa do CRISP-DM. "Principal" marca onde o papel lidera; "apoio" marca onde ele contribui. Matriz transcrita das barras do slide original.

## Slide 10 (tecnologias)
- Tecnologias utilizadas ao longo da disciplina
- Linguagem de programação / IDE
- Manipulação de dados tabulares
- Visualização de dados
- Aprendizado de máquina / Estatística

> Nota do apresentador: Ferramentas da disciplina: Python com Jupyter; NumPy e pandas para dados tabulares; seaborn e Matplotlib para visualização; scikit-learn e statsmodels para aprendizado de máquina e estatística.

## Slide 11 (cronograma)
- Cronograma de aulas
- #
- Unidades
- Aula
- 01
- Unidade 1: Fundamentos
- Apresentação da disciplina / Fundamentos / Entendimento do problema
- 02
- Unidade 2: Explorar e preparar
- Análise exploratória e preparação dos dados
- 03
- Unidade 3: Construir modelos
- Transformação dos dados / Modelagem / Hiperparâmetros
- 04
- Unidade 4: Aprender com rótulos
- Algoritmos de aprendizado supervisionado
- 05
- Unidade 5: Descobrir padrões
- Algoritmos de aprendizado não supervisionado

> Nota do apresentador: Cinco aulas: fundamentos e entendimento do problema; análise exploratória e preparação dos dados; transformação, modelagem e hiperparâmetros; algoritmos supervisionados; algoritmos não supervisionados.

## Slide 12 (entregas)
- Cronograma de entregas
- 1º Entrega
- Canvas do Problema
- Problema, objetivos e critérios de sucesso definidos
- 2º Entrega
- Análise exploratória
- Exploração, qualidade e preparação dos dados
- 3º Entrega
- Treinamento dos Modelos
- Treino, validação e comparação de modelos
- 4º Entrega
- Repositório do projeto
- Código, notebooks e documentação do projeto publicados

> Nota do apresentador: Quatro entregas do projeto em grupo: o canvas do problema, a análise exploratória, o treinamento dos modelos e, por fim, o repositório do projeto com código, notebooks e documentação.

## Slide 13 (projeto)
- AVALIAÇÃO · PROJETO FINAL EM GRUPO
- Composição da nota
- Formativa e progressiva: a nota se forma ao longo do projeto, não numa prova.
- 30%
- 40%
- 30%
- 30%
- Atividades formativas individuais
- Exercícios ao longo das unidades
- 40%
- Entregas de equipe
- Canvas do problema, análise exploratória e treinamento dos modelos
- 30%
- Projeto final
- Repositório do projeto: código, notebooks e documentação
- Cada atividade individual prepara a entrega de equipe correspondente
- Formativa
- Progressiva
- 4 entregas
- Rubricas em 4 níveis

> Nota do apresentador: Composição da nota: 30% atividades formativas individuais, 40% entregas de equipe (canvas do problema, análise exploratória e treinamento dos modelos) e 30% projeto final (repositório). A nota é formativa e progressiva: se forma ao longo do projeto. O problema do projeto em grupo é indicado pelo professor.

## Slide 14 (exemplo-vinhos)
- Exemplos de projeto final
- EXEMPLO 1
- Trajetória dos alunos
- github.com/trajetoria-alunos

> Nota do apresentador: Projeto de turma anterior: recomendação de vinhos a partir de características como safra, preço, acidez e corpo. Os repositórios estão na organização atlantico-academy no GitHub.

## Slide 15 (encerramento)
- 02
- Encerramento
- Resumo, dúvidas e plano de ação

> Nota do apresentador: Hora de fechar a aula. A animação mostra pontos dispersos se organizando em três grupos, uma imagem do que é encontrar padrões em dados.

## Slide 16 (resumo)
- Resumo geral e dúvidas
- Apresentação do professor
- Concluído
- Apresentação da disciplina
- Concluído
- Apresentação da turma
- Concluído
- Dúvidas?
- Agora

> Nota do apresentador: Recapitule o que foi feito na aula e abra espaço para perguntas.

## Slide 17 (plano)
- PLANO DE AÇÃO · PREPARAÇÃO PARA A AULA 2
- A lista do que não se entende
- Chegue com os dados carregados, o dicionário preenchido e uma lista escrita das dúvidas. A Aula 2 começa por essa lista.
- Carregar os dados do projeto
- Arquivos originais na pasta data/raw/, sem alteração
- Preencher o dicionário de dados
- O que significa cada coluna, seu tipo e sua unidade
- Escrever a lista de dúvidas
- Tudo o que não ficou claro nos dados ou no problema
- Dúvida escrita é ponto de partida; dúvida não escrita vira meia hora perdida
- data/raw/
- Dicionário de dados
- Lista de dúvidas
- Aula 2

> Nota do apresentador: Preparação para a Aula 2 (análise exploratória e preparação dos dados): carregar os dados do projeto em data/raw/, preencher o dicionário de dados e escrever a lista de dúvidas. A Aula 2 começa pela lista de cada equipe.

## Slide 18 (obrigado)
- · CIÊNCIA DE DADOS · Aprendizado de Máquina
- Obrigado!

> Nota do apresentador: Encerramento da aula 00.
