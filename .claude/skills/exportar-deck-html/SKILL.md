---
name: exportar-deck-html
description: Exporta um deck do artefato Slides (claude.ai) como um .html único, offline e COM as animações, e audita o resultado (captura de cada slide e proporção de cores 60-30-10 no padrão Agendare). Use SEMPRE que o usuário disser /exportar-deck-html, exportar o deck para html, gerar o html animado, a exportação perdeu as animações, atualizar o html da pasta Aulas, auditar as cores do deck, conferir o 60-30-10, ou mudar um deck do Slides e quiser o .html de novo. NÃO cria nem edita slides: isso é do artefato Slides ou do pipeline Mira (/mira-new, /mira-builder).
---

# Skill: Exportar deck HTML (animado e auditado)

## Objetivo

O "Exportar → HTML" do Slides gera um retrato estático: perde as transições, as
animações CSS/SMIL e transforma as cenas `x-embed` em imagens. Esta skill monta o
HTML direto do código-fonte do deck, reaproveita da exportação só as imagens e a
fonte de ícones, valida o resultado e mede as cores.

Trate o usuário pelo nome e escreva em pt-br (ver `.claude/skills/_shared/idioma.md`
se existir; senão, acentuação correta e sem travessão).

## Ferramentas (já no projeto)

Todas em `tools/exportar-deck-animado/`:

| Script | Faz |
|---|---|
| `exportar_deck_animado.py <project> <exportacao.html> <saida.html>` | gera o HTML animado; sai com código 2 se imagens ou ícones faltarem |
| `capturar_slides.py <saida.html> <pasta_png>` | PNG de cada slide com as entradas concluídas + `contato.png` |
| `auditar_cores.py <pasta_png> --deck <deck.json>` | tabela por slide e do deck inteiro contra o 60-30-10 |

Regras de design que a auditoria aplica: `references/regras-design.md` (leia antes
de sugerir qualquer ajuste de cor).

## Fluxo

### 1. Identificar o deck e a exportação

- **Artefato:** slug ou link do Slides (ex.: `https://claude.ai/artifact/...`). Se o
  usuário não disser, use o deck que está aberto na conversa ou pergunte.
- **Exportação do Slides:** o usuário exporta pelo próprio Slides (Exportar → HTML) e
  salva em `Aulas/`. Claude não consegue disparar essa exportação. Procure o `.html`
  mais recente em `Aulas/` com o título do deck e confirme com o usuário se houver dúvida.
- **Saída:** `Aulas/<título do deck>.html`, sem os caracteres que o Windows não aceita
  (o `:` some). Ex.: o deck "00 - Ciência de Dados: A disciplina aprendizado de máquina"
  gera `Aulas/00 - Ciência de Dados A disciplina aprendizado de máquina.html`. O script
  calcula esse nome sozinho quando a saída não é informada. Se a exportação do Slides
  tiver o mesmo nome, ela é lida primeiro e depois substituída pela versão animada.

### 2. Baixar a pasta project/ na versão atual

1. `list_files` no artefato: anote a `version` e os caminhos `project/deck.json`,
   `project/deck.css` e `project/slides/*.html`.
2. `read_file` com `paths` (todos esses arquivos numa chamada). Os arquivos são salvos
   no disco; use a pasta `.../project` que a resposta indicar.
3. Nunca reaproveite uma cópia antiga: a lista `order` do `deck.json` define a
   ordem e a quantidade de slides, e uma cópia velha faz os ícones virarem círculos.

### 3. Gerar o HTML animado

```bash
python tools/exportar-deck-animado/exportar_deck_animado.py "<pasta project>" "Aulas/<exportação>.html"
```

**Sem exportação do Slides:** baixe as imagens do deck com `list_assets` e `read_asset`
(uma por `/_blob/<id>` usado nos slides), salve cada uma como `<id>.<png|jpg|svg>` numa
pasta do scratchpad e rode sem a exportação. Os ícones `x-icon` saem desenhados pelo
próprio script:

```bash
python tools/exportar-deck-animado/exportar_deck_animado.py "<pasta project>" --imagens "<pasta de imagens>" --pasta Aulas
```

- **Código 0:** siga.
- **Código 2 / `AVISO: glifos ... não batem` / imagens sem par:** a exportação e a
  pasta `project/` são de versões diferentes (o deck mudou depois de exportar, ou o
  contrário). Peça ao usuário para exportar de novo e repita os passos 2 e 3. Não
  entregue o arquivo como pronto.

### 4. Capturar e conferir

```bash
python tools/exportar-deck-animado/capturar_slides.py "Aulas/<título do deck>.html" "<scratchpad>/captura"
```

Use a pasta de scratchpad da sessão (capturas são arquivos de trabalho, não vão para
o projeto). Abra `contato.png` com Read e confira: todos os slides aparecem, nada
cortado ou apagado, ícones no tamanho certo, cenas animadas presentes.

### 5. Auditar as cores

```bash
python tools/exportar-deck-animado/auditar_cores.py "<scratchpad>/captura" --deck "<pasta project>/deck.json"
```

Leia o resultado à luz de `references/regras-design.md`. A meta vale para o deck
inteiro, não para cada slide.

### 6. Relatar

Em pt-br, curto:
- arquivo gerado (link markdown relativo) e número de slides;
- tabela do deck inteiro (claro, azul, destaque) com a situação de cada papel;
- slides que mais puxam a proporção para fora da meta, se houver;
- o que não foi verificado.

**Não altere o deck por conta própria.** Se a auditoria apontar desvio, proponha os
ajustes (seguindo as regras de design) e aplique só se o usuário pedir. Depois de
qualquer ajuste publicado no artefato, repita os passos 2 a 5.

## Regras inegociáveis

- Leia do artefato, escreva só em `Aulas/` (o HTML) e no scratchpad (capturas).
- A pasta `project/` e a exportação precisam ser da mesma versão do deck.
- Não publique o HTML como artefato nem o envie a serviços externos sem o usuário pedir.
