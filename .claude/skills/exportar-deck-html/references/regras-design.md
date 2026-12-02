# Regras de design dos decks (Agendare)

Fonte: design system Agendare (`project/ds/agendare/tokens.json` no artefato). Estas
regras saíram dos ajustes feitos no deck "00 - Ciência de Dados: A disciplina
aprendizado de máquina".

## Paleta

| Token | Hex | Papel |
|---|---|---|
| `--ag-white` / `--ag-tint` / `--ag-tint-2` | #FFFFFF / #F1F3FF / #E3E7FD | fundo e cards (claro) |
| `--ag-blue` / `--ag-blue-600` | #2942F2 / #0D24D9 | secundária: capas, divisores, painéis, destaques de título |
| `--ag-cyan` | #0BF4E3 | destaque |
| `--ag-ink` / `--ag-muted` | #121728 / #4B5168 | texto |
| `--ag-on-blue` | #DCE1FF | texto secundário sobre azul |

Tipografia: Montserrat (300 a 700). Use sempre as variáveis, nunca hex solto no slide.

## 60-30-10, no deck inteiro

| Papel | Grupo | Meta | Faixa aceita |
|---|---|---|---|
| Dominante | claro | 60% | 52 a 66% |
| Secundária | azul | 30% | 24 a 36% |
| Destaque | ciano + texto escuro | 10% | 7 a 14% |

- A regra é do **deck**, não de cada slide: slide de conteúdo branco passa de 80% de
  claro sozinho, e isso é normal. Equilibre com capa, divisores e painéis azuis.
- Como subir o azul: fundo azul em slides de abertura, divisor, frase de impacto e
  encerramento; painel azul lateral (cerca de 40% da largura) em slides de lista.
- Como subir o ciano: formas, não texto. Barras de gráfico, pílulas de status,
  quadrinhos de ícone, sombra sólida atrás de foto, faixa no topo de cards, card de
  chamada (ex.: "Dúvidas?") e, no máximo, um slide de destaque com fundo ciano.

## Contraste

- **Ciano nunca como texto sobre branco** (contraste de cerca de 1,4:1).
- Sobre ciano: texto em `--ag-ink` ou `--ag-blue-600`.
- Sobre azul: texto branco, destaque em ciano, texto secundário em `--ag-on-blue`;
  rodapé com a classe `foot-dark`.

## Estrutura fixa

- Rodapé em todos os slides: "Ciência de dados · Aprendizado de Máquina" e o número
  da página (exceto capa e encerramento, se o usuário preferir).
- Usar "a disciplina", nunca "o curso".
- Animações: entrada com coreografia e depois loop contínuo nas cenas; no Slides,
  SMIL com passos de pelo menos 333 ms (666 ms em loops de ida e volta).
