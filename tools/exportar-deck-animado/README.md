# Exportar deck animado

Gera um `.html` único, offline e **com as animações** a partir do deck do Slides
(o "Exportar HTML" do Slides tira um retrato estático: perde as transições, as
animações CSS/SMIL e transforma as cenas `x-embed` em imagens).

O gerador monta o HTML direto do código-fonte do deck e reaproveita da exportação
do Slides só o que não está no código: as imagens (em base64) e a fonte de ícones.

## Scripts por deck

Cada deck tem um script próprio nesta pasta e a cópia da pasta `project/` em
`projetos/<nome>/project`. Script, pasta e HTML em `Aulas/` seguem o mesmo padrão
de nome: `<número> - Ciência de Dados - <Assunto>`.

| Script | Saída |
|---|---|
| `00 - Ciência de Dados - A disciplina aprendizado de máquina.py` | `Aulas/00 - Ciência de Dados - A disciplina aprendizado de máquina.html` |
| `01 - Ciência de Dados - Estatística descritiva.py` | `Aulas/01 - Ciência de Dados - Estatística descritiva.html` |
| `02 - Ciência de Dados - Visualização de dados.py` | `Aulas/02 - Ciência de Dados - Visualização de dados.html` |
| `03 - Ciência de Dados - Limpeza de dados.py` | `Aulas/03 - Ciência de Dados - Limpeza de dados.html` |
| `07 - Ciência de Dados - Validação cruzada.py` | `Aulas/07 - Ciência de Dados - Validação cruzada.html` |
| `06 - Ciência de Dados - Introdução ao aprendizado de máquina.py` | `Aulas/06 - Ciência de Dados - Introdução ao aprendizado de máquina.html` |
| `04 - Ciência de Dados - Transformação de dados.py` | `Aulas/04 - Ciência de Dados - Transformação de dados.html` |
| `05 - Ciência de Dados - Análise exploratória de dados.py` | `Aulas/05 - Ciência de Dados - Análise exploratória de dados.html` |
| `08 - Ciência de Dados - Regressão na prática.py` | `Aulas/08 - Ciência de Dados - Regressão na prática.html` |
| `09 - Ciência de Dados - Agrupamento na prática.py` | `Aulas/09 - Ciência de Dados - Agrupamento na prática.html` |
| `10 - Ciência de Dados - Detecção de anomalias na prática.py` | `Aulas/10 - Ciência de Dados - Detecção de anomalias na prática.html` |

```powershell
python "tools/exportar-deck-animado/02 - Ciência de Dados - Visualização de dados.py" --auditar
```

O nome do HTML vem da constante `NOME` do script, não do título do `deck.json`.
Quando o deck mudar no Slides, baixe de novo a pasta `project/` para
`projetos/<nome>/project` e rode o script.

## O que você precisa

1. **Pasta `project/` do artefato**, atualizada, com:
   - `deck.json` (a lista `order` define a ordem dos slides);
   - `deck.css`;
   - `slides/<id>.html`.

   Peça ao Claude: *"baixe os arquivos do projeto do artefato para uma pasta"*.
   Os arquivos precisam ser da mesma versão do deck que você exportou.
2. **O HTML exportado pelo Slides** (botão Exportar → HTML), da mesma versão.
3. As fontes Montserrat já estão em `fonts/` nesta pasta.

## Como rodar

```powershell
python tools/exportar-deck-animado/exportar_deck_animado.py "<pasta project>" "Aulas/<nome>.html"
```

O arquivo gerado recebe o título do deck como nome, na mesma pasta da exportação,
sem os caracteres que o Windows não aceita (ex.: "00 - Ciência de Dados: A disciplina
aprendizado de máquina" vira `00 - Ciência de Dados A disciplina aprendizado de máquina.html`).
Para outro nome, passe o caminho de saída como terceiro argumento.

Opcional: `--fontes <pasta>` para usar outros woff2 da Montserrat.

Sem a exportação do Slides, informe as imagens do deck numa pasta, cada uma salva como
`<id do blob>.<png|jpg|webp|gif|svg>`, e a pasta de saída. Os ícones são desenhados pelo
próprio script:

```powershell
python tools/exportar-deck-animado/exportar_deck_animado.py "<pasta project>" --imagens "<pasta de imagens>" --pasta Aulas
```

Ao terminar, o script imprime o número de slides, as imagens sem par e os ícones
mapeados. Se aparecer `AVISO: glifos ... e ícones ... não batem`, a pasta
`project/` e a exportação são de versões diferentes: baixe as duas de novo.

Se a exportação e a pasta `project/` forem de versões diferentes, o script avisa e
sai com código 2.

## Conferir e auditar as cores

```powershell
python tools/exportar-deck-animado/capturar_slides.py "Aulas/<título do deck>.html" "<pasta de capturas>"
```

```powershell
python tools/exportar-deck-animado/auditar_cores.py "<pasta de capturas>" --deck "<pasta project>/deck.json"
```

O primeiro gera um PNG por slide e a folha `contato.png`. O segundo mede a regra
60-30-10 no deck inteiro (claro 60%, azul 30%, ciano e texto 10%).

No Claude, a skill `/exportar-deck-html` faz tudo isso em sequência: baixa a pasta
`project/` do artefato, gera, captura, audita e relata.

## Como apresentar

Abra o `.html` gerado no navegador (funciona por `file://`, sem internet).

| Tecla / ação | Efeito |
|---|---|
| → · Espaço · Enter · PageDown | próximo passo de clique (fragmento) ou próximo slide |
| ← · Backspace · PageUp | desfaz o último passo ou volta ao slide anterior (com tudo mostrado) |
| Home / End | primeiro / último |
| F | tela cheia |
| clique à direita / à esquerda | avança / volta |

A URL guarda o slide atual (`#5`), então recarregar mantém a posição.

Os passos de clique seguem a ordem do Slides: primeiro os fragmentos com
`data-fragment-index`, do menor para o maior, depois os demais na ordem do arquivo.
As cenas `x-embed` só carregam quando o slide entra, então a animação de entrada
começa na chegada. Para ver cada slide já com todos os passos mostrados (como no
editor do Slides), abra com `?final` na URL; é o que `capturar_slides.py` usa.

### Janelas de ajuda (botão ?)

No Slides nada é clicável, mas no HTML gerado um elemento com a classe `qm-<id>`
vira um botão que abre, numa janela sobre o slide, o card com a classe `mdl-<id>`.
O card fica num slide **oculto** do deck (`<section … hidden>`, no fim da ordem),
para o texto continuar editável no Slides. Slides ocultos não entram na navegação
nem na numeração. A janela abre só no clique do ?. Esc, × ou um clique fora fecham;
com ela aberta, as setas só fecham. Exemplo: deck 07, slide 27 (inércia, silhueta e
Davies-Bouldin), com os slides ocultos `ajuda-inercia`, `ajuda-silhueta` e `ajuda-db`.
