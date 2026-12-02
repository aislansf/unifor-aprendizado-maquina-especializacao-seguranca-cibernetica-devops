"""Mede a proporção de cores (regra 60-30-10) nas capturas dos slides.

Uso:
    python auditar_cores.py <pasta_capturas> [--deck <deck.json>] [--relatorio <arquivo.md>]

Cada pixel vai para o grupo da cor do design system Agendare mais próxima:
claro (branco e tints), azul, ciano, escuro (rich black e cinzas de texto) ou
outros (fotos, logos coloridos). A regra vale para o DECK INTEIRO:
60% claro (dominante), 30% azul (secundária), 10% de destaque (ciano + texto escuro).
"""
import argparse, glob, json, os, re
import sys as _sys
_sys.stdout.reconfigure(encoding="utf-8")
from PIL import Image

PALETA = {  # tokens do design system Agendare
    'claro': [(255, 255, 255), (241, 243, 255), (227, 231, 253), (213, 218, 238), (220, 225, 255)],
    'escuro': [(18, 23, 40), (75, 81, 104), (143, 151, 179)],
    'azul': [(41, 66, 242), (13, 36, 217)],
    'ciano': [(11, 244, 227)],
}
META = {'claro': (52, 66), 'azul': (24, 36), 'destaque': (7, 14)}  # faixas aceitas, em %
LIMIAR = 70 ** 2

cores = [(g, c) for g, cs in PALETA.items() for c in cs]
cache = {}
def grupo(p):
    if p not in cache:
        d, g = min(((p[0]-c[0])**2 + (p[1]-c[1])**2 + (p[2]-c[2])**2, g) for g, c in cores)
        cache[p] = g if d < LIMIAR else 'outros'
    return cache[p]

ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
ap.add_argument('capturas')
ap.add_argument('--deck', help='deck.json do artefato, para nomear os slides')
ap.add_argument('--relatorio', help='grava o relatório em Markdown neste arquivo')
args = ap.parse_args()

pngs = sorted(glob.glob(os.path.join(args.capturas, 's*.png')), key=lambda p: int(re.search(r's(\d+)\.png$', p).group(1)))
ids = json.load(open(args.deck, encoding='utf8'))['order'] if args.deck else []
grupos = ['claro', 'azul', 'ciano', 'escuro', 'outros']
linhas, soma = [], dict.fromkeys(grupos, 0.0)
for i, p in enumerate(pngs):
    im = Image.open(p).convert('RGB').resize((480, 270))
    cnt = dict.fromkeys(grupos, 0)
    px = im.get_flattened_data() if hasattr(im, 'get_flattened_data') else im.getdata()
    for q in px:
        cnt[grupo(q)] += 1
    tot = sum(cnt.values())
    pc = {g: cnt[g] * 100 / tot for g in grupos}
    for g in grupos:
        soma[g] += pc[g]
    nome = ids[i] if i < len(ids) else os.path.basename(p)
    linhas.append((i + 1, nome, pc))

n = len(linhas) or 1
deck = {g: soma[g] / n for g in grupos}
deck['destaque'] = deck['ciano'] + deck['escuro']

def ok(chave):
    lo, hi = META[chave]
    return 'ok' if lo <= deck[chave] <= hi else ('abaixo' if deck[chave] < lo else 'acima')

out = ['# Auditoria de cores 60-30-10', '',
       '| # | Slide | Claro | Azul | Ciano | Escuro | Outros |', '|---|---|---|---|---|---|---|']
for num, nome, pc in linhas:
    out.append('| %d | %s | %s |' % (num, nome, ' | '.join('%.0f%%' % pc[g] for g in grupos)))
out += ['', '## Deck inteiro', '',
        '| Papel | Grupo | Medido | Meta | Situação |', '|---|---|---|---|---|',
        '| 60%% dominante | claro | %.1f%% | 60%% | %s |' % (deck['claro'], ok('claro')),
        '| 30%% secundária | azul | %.1f%% | 30%% | %s |' % (deck['azul'], ok('azul')),
        '| 10%% destaque | ciano + escuro | %.1f%% (ciano %.1f%%) | 10%% | %s |' % (deck['destaque'], deck['ciano'], ok('destaque')),
        '', 'Outros (fotos e logos): %.1f%%' % deck['outros']]
texto = '\n'.join(out)
print(texto)
if args.relatorio:
    open(args.relatorio, 'w', encoding='utf8').write(texto + '\n')
