# Briefing: 00 - Ciência de Dados: A disciplina aprendizado de máquina
**Fonte:** references do deck (texto): `_tema.md`, `artefato-slides/` (18 slides do artefato Slides) e `fontes.md`
**Data da extração:** 2026-11-23

## Essência em uma frase
Aula 00 da disciplina de Aprendizado de Máquina da Especialização em Segurança Cibernética com foco em DevOps: apresenta o professor, o escopo, o método (CRISP-DM), as ferramentas, o cronograma, as entregas e a avaliação, para que a turma saia sabendo o que vai aprender, como vai trabalhar e o que preparar para a Aula 2.

## Público e objetivo
- **Público:** alunos da especialização (perfil de segurança e DevOps, não necessariamente cientistas de dados).
- **Ponto de chegada declarado:** "cientista de dados iniciante", capaz de atuar do entendimento do problema até a modelagem.
- **Ação esperada ao final:** chegar à Aula 2 com os dados carregados, o dicionário de dados preenchido e uma lista escrita de dúvidas.

## Conceitos-chave (candidatos a slide)
1. **Capa e boas-vindas**: "Ciência de dados · Aprendizado de máquina", Aula 00. Abre a conversa e situa a especialização. Sugestão visual: capa com animação de pontos que se organizam em padrões.
2. **Quem sou eu**: mestre em ciência da computação, mais de 20 anos no mercado de tecnologia, engenheiro de IA e cientista de dados, desenvolvedor de soluções transformadoras; faixa de marcas e instituições (FNDE/MEC/Governo Federal, Dell, Escola de Saúde Pública do Ceará, Atlântico, LAPISCO, Centec, M. Dias Branco). Gera credibilidade. Sugestão visual: card com foto e faixa de logos.
3. **O que a disciplina não vai ensinar**: Python no detalhe; estatística e probabilidade; Business Intelligence; todos os modelos de aprendizado de máquina; aplicações em deploy. Alinha expectativa e evita frustração. Sugestão visual: comparacao (o que é e o que não é escopo).
4. **Dedicação semanal: 9h**: aulas presenciais 4h, preparação para aula 2h, reuniões de equipe 1h, atividades 1h, tirar dúvidas 1h. Mostra o compromisso real. Sugestão visual: metricas (barras horizontais proporcionais).
5. **Objetivo da disciplina**: operar em quase todas as camadas de um projeto de ciência de dados, do entendimento do problema até a modelagem; ponto de chegada: cientista de dados iniciante. Sugestão visual: frase-manifesto com destaque.
6. **O ciclo CRISP-DM**: seis etapas, cada uma com pergunta e entrega:
   - 01 Entendimento do negócio: "O que queremos resolver?" → problema e metas definidos
   - 02 Entendimento dos dados: "O que os dados revelam?" → diagnóstico dos dados
   - 03 Preparação dos dados: "Como tornar os dados utilizáveis?" → base pronta para modelar
   - 04 Modelagem: "Que abordagem resolve o problema?" → modelos candidatos
   - 05 Avaliação: "O resultado atende ao negócio?" → decisão sobre a solução
   - 06 Implantação: "Como colocar a solução em uso?" → solução em uso e monitorada
   Escopo da disciplina: etapas 01 a 04. Idas e vindas entre etapas e retorno da avaliação ao entendimento do negócio. Sugestão visual: d3-fluxo (ciclo com um orb percorrendo as etapas, cada cartão acende quando o orb passa).
7. **Papéis em um projeto de ciência de dados** (principal / apoio por etapa do CRISP-DM):
   - Analista de negócio: principal em negócio; apoio em dados e avaliação
   - Analista de dados: principal em dados; apoio em negócio e preparação
   - Cientista de dados: principal em dados, modelagem e avaliação
   - Engenheiro de ML / estatístico: principal em modelagem
   - Engenheiro de dados: principal em preparação; apoio em dados
   - Engenheiro de MLOps: principal em implantação; apoio em negócio
   Sugestão visual: matriz papel × etapa animada.
8. **Tecnologias**: linguagem e IDE (Python, Jupyter); dados tabulares (NumPy, pandas); visualização (seaborn, Matplotlib); aprendizado de máquina e estatística (scikit-learn, statsmodels). Sugestão visual: quatro cards com logos.
9. **Cronograma de aulas (5 unidades)**:
   - Unidade 1, Fundamentos: apresentação da disciplina, fundamentos e entendimento do problema
   - Unidade 2, Explorar e preparar: análise exploratória e preparação dos dados
   - Unidade 3, Construir modelos: transformação dos dados, modelagem e hiperparâmetros
   - Unidade 4, Aprender com rótulos: algoritmos de aprendizado supervisionado
   - Unidade 5, Descobrir padrões: algoritmos de aprendizado não supervisionado
   Sugestão visual: timeline.
10. **Cronograma de entregas (4 entregas do projeto em grupo)**: 1º canvas do problema (problema, objetivos e critérios de sucesso); 2º análise exploratória (exploração, qualidade e preparação dos dados); 3º treinamento dos modelos (treino, validação e comparação); 4º repositório do projeto (código, notebooks e documentação publicados). Sugestão visual: timeline com marcos.
11. **Composição da nota**: 30% atividades formativas individuais (exercícios ao longo das unidades); 40% entregas de equipe (canvas, análise exploratória e treinamento); 30% projeto final (repositório). Formativa e progressiva, 4 entregas, rubricas em 4 níveis; cada atividade individual prepara a entrega de equipe correspondente. Sugestão visual: metricas (barra única 30/40/30 que se preenche).
12. **Exemplo de projeto final**: "Trajetória dos alunos" (github.com/trajetoria-alunos). Sugestão visual: card com captura do repositório.
13. **Encerramento e resumo**: apresentação do professor, da disciplina e da turma concluídas; espaço para dúvidas. Sugestão visual: checklist que se completa.
14. **Plano de ação: preparação para a Aula 2**: "A lista do que não se entende": carregar os dados do projeto (`data/raw/`, sem alteração), preencher o dicionário de dados (significado, tipo e unidade de cada coluna) e escrever a lista de dúvidas. "Dúvida escrita é ponto de partida; dúvida não escrita vira meia hora perdida." Sugestão visual: lista que vai sendo marcada.
15. **Obrigado**: fechamento.

## Dados e números
- Dedicação semanal: 9h (4h aulas presenciais, 2h preparação, 1h reuniões de equipe, 1h atividades, 1h dúvidas).
- 5 unidades / 5 aulas.
- 6 etapas do CRISP-DM; escopo da disciplina: etapas 01 a 04.
- 6 papéis de um projeto de ciência de dados.
- 8 ferramentas em 4 categorias.
- 4 entregas do projeto em grupo.
- Nota: 30% individual, 40% entregas de equipe, 30% projeto final; rubricas em 4 níveis.
- Professor: mais de 20 anos no mercado de tecnologia.

## Trechos de código emblemáticos
Não há código na fonte. Candidatos naturais para a Aula 00, se quiser: a estrutura de pastas do projeto (`data/raw/`) e um `import pandas as pd` de leitura do primeiro dataset.

## Narrativa sugerida
1. **Abertura**: capa, boas-vindas, quem sou eu.
2. **A disciplina**: o que é e o que não é escopo, objetivo e ponto de chegada, dedicação semanal.
3. **Como trabalhamos**: ciclo CRISP-DM (com o escopo 01 a 04), papéis em um projeto, ferramentas.
4. **Linha do tempo e avaliação**: cronograma das 5 unidades, 4 entregas, composição da nota, exemplo de projeto.
5. **Fechamento**: resumo e dúvidas, plano de ação para a Aula 2, obrigado.

## Lacunas
- **Imagens não copiadas**: a foto do professor, as logos de marcas e instituições, as logos das ferramentas e a captura do exemplo de projeto estão no artefato, mas não em `references/`. Para usá-las no deck Mira, coloque os arquivos em `references/`.
- **Inconsistências a confirmar na fonte:**
  - A nota do slide de dedicação fala em "cerca de 8 horas", mas o slide diz 9h (a soma das barras também dá 9h).
  - O slide de exemplo mostra "Trajetória dos alunos" (github.com/trajetoria-alunos), mas a nota ainda descreve o projeto de vinhos espanhóis da organização atlantico-academy.
  - A capa escreve "CIBERNETICA" sem acento.
- **A confirmar pelo professor**: pesos 30/40/30, existência das atividades individuais e as rubricas em 4 níveis (vieram de outra disciplina como referência); os itens do slide "O que a disciplina não vai ensinar" não têm explicação na nota.
- **Datas**: o cronograma e as entregas não têm datas.
- **Plano de ação**: as tarefas administrativas antigas (nivelamento, formulário de mapeamento, Discord, AVA) saíram do deck; confirmar se ainda valem.
