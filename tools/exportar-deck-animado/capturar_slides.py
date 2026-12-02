"""Captura cada slide do HTML animado como PNG, com as animações de entrada concluídas
e todos os passos de clique (fragmentos) já mostrados, como o editor do Slides exibe.

Uso:
    python capturar_slides.py <deck_animado.html> <pasta_saida> [--navegador <exe>]

Gera <pasta_saida>/s1.png ... sN.png (1920x1080) e <pasta_saida>/contato.png
(todas as miniaturas numa folha). Usa Chrome ou Edge em modo headless.
"""
import argparse, os, re, shutil, subprocess, sys, tempfile
import sys as _sys
_sys.stdout.reconfigure(encoding="utf-8")
from PIL import Image

CANDIDATOS = [
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
    '/usr/bin/google-chrome', '/usr/bin/chromium',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
]
# a transição .deck-in e as entradas .rise começam transparentes: sem isto a captura sai apagada
CONGELAR = ('*,*::before,*::after{animation-duration:1ms!important;animation-delay:0s!important;'
            'animation-iteration-count:1!important;transition:none!important}')

ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
ap.add_argument('html')
ap.add_argument('saida')
ap.add_argument('--navegador', help='caminho do Chrome/Edge (padrão: detecta)')
args = ap.parse_args()

nav = args.navegador or next((c for c in CANDIDATOS if os.path.exists(c)), None) or shutil.which('chrome') or shutil.which('msedge')
if not nav:
    sys.exit('ERRO: Chrome ou Edge não encontrado; passe --navegador <exe>')

t = open(args.html, encoding='utf8').read()
n_slides = len(re.findall(r'<section data-n="\d+"', t))
if not n_slides:
    sys.exit('ERRO: nenhum <section data-n> encontrado; o arquivo veio do exportar_deck_animado.py?')

os.makedirs(args.saida, exist_ok=True)
tmp = tempfile.mkdtemp(prefix='captura-deck-')
cap = os.path.join(tmp, 'cap.html')
open(cap, 'w', encoding='utf8').write(t.replace('</style>', CONGELAR + '\n</style>', 1))
url = 'file:///' + cap.replace('\\', '/').lstrip('/')

falhas = []
for n in range(1, n_slides + 1):
    png = os.path.abspath(os.path.join(args.saida, 's%d.png' % n))
    if os.path.exists(png):
        os.remove(png)
    subprocess.run([nav, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--user-data-dir=' + os.path.join(tmp, 'perfil'),
                    '--window-size=1920,1080', '--virtual-time-budget=6000',
                    '--screenshot=' + png, '%s?final#%d' % (url, n)],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    if not os.path.exists(png):
        falhas.append(n)

cols = 6
rows = (n_slides + cols - 1) // cols
folha = Image.new('RGB', (cols * 320, rows * 180), (255, 255, 255))
for n in range(1, n_slides + 1):
    p = os.path.join(args.saida, 's%d.png' % n)
    if os.path.exists(p):
        folha.paste(Image.open(p).convert('RGB').resize((320, 180)), (((n - 1) % cols) * 320, ((n - 1) // cols) * 180))
folha.save(os.path.join(args.saida, 'contato.png'))
shutil.rmtree(tmp, ignore_errors=True)

print('capturas: %d de %d | falhas: %s | folha: %s' % (n_slides - len(falhas), n_slides, falhas or 'nenhuma',
                                                       os.path.join(args.saida, 'contato.png')))
sys.exit(1 if falhas else 0)
