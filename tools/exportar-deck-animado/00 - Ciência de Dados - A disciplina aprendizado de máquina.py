"""Gera o HTML animado do deck "00 - Ciência de Dados - A disciplina aprendizado de máquina".

Artefato: https://claude.ai/artifact/X6kAa8MLfzvTGmms8dp6aq
Saída:    Aulas/00 - Ciência de Dados - A disciplina aprendizado de máquina.html

O código-fonte do deck (deck.json, deck.css e slides/) fica em
projetos/00 - Ciência de Dados - A disciplina aprendizado de máquina/project, ao lado deste script.
Quando o deck mudar no Slides, peça ao Claude para baixar a pasta project/ de novo
para esse lugar e rode este script outra vez.

Uso (na raiz do repositório):
    python "tools/exportar-deck-animado/00 - Ciência de Dados - A disciplina aprendizado de máquina.py"
    python "tools/exportar-deck-animado/00 - Ciência de Dados - A disciplina aprendizado de máquina.py" --auditar

--auditar também captura cada slide em PNG e mede a regra 60-30-10 do deck inteiro.
--projeto <pasta> usa outra pasta project/ (por exemplo, uma baixada agora do artefato).
"""
import argparse, glob, os, shutil, subprocess, sys, tempfile

sys.stdout.reconfigure(encoding="utf-8")

NOME = "00 - Ciência de Dados - A disciplina aprendizado de máquina"
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
PROJETO_PADRAO = os.path.join(AQUI, "projetos", NOME, "project")
AULAS = os.path.join(RAIZ, "Aulas")

ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
ap.add_argument("--projeto", default=PROJETO_PADRAO, help="pasta project/ do artefato (padrão: cópia salva ao lado deste script)")
ap.add_argument("--auditar", action="store_true", help="captura os slides e audita o 60-30-10")
ap.add_argument("--capturas", help="pasta para os PNG da auditoria (padrão: pasta temporária)")
args = ap.parse_args()

saida = os.path.join(AULAS, NOME + ".html")
os.makedirs(AULAS, exist_ok=True)

# As fotos e logos do deck ficam em imagens/, cada uma salva como <id do blob>.<ext>
# (o id é o que aparece em src="/_blob/<id>" nos slides). Se entrar uma imagem nova no
# deck, salve-a ali com esse nome. Os ícones são desenhados pelo exportador.
imagens = os.path.join(AQUI, "projetos", NOME, "imagens")
os.makedirs(imagens, exist_ok=True)


def rodar(*cmd):
    print(">", " ".join(f'"{c}"' if " " in c else c for c in cmd), flush=True)
    r = subprocess.run([sys.executable, *cmd])
    if r.returncode:
        sys.exit(r.returncode)


# O exportador nomeia o arquivo pelo título do deck.json. Para o nome em Aulas/ seguir
# sempre o padrão "<número> - Ciência de Dados - <Assunto>", gera numa pasta temporária
# e move para o nome fixo acima.
with tempfile.TemporaryDirectory(prefix="deck-00-") as tmp:
    rodar(os.path.join(AQUI, "exportar_deck_animado.py"), args.projeto, "--imagens", imagens, "--pasta", tmp)
    gerados = glob.glob(os.path.join(tmp, "*.html"))
    if len(gerados) != 1:
        sys.exit(f"ERRO: esperado um .html em {tmp}, achei {len(gerados)}")
    shutil.move(gerados[0], saida)
print("HTML gerado:", saida)

if args.auditar:
    capturas = args.capturas or tempfile.mkdtemp(prefix="captura-00-")
    rodar(os.path.join(AQUI, "capturar_slides.py"), saida, capturas)
    rodar(os.path.join(AQUI, "auditar_cores.py"), capturas, "--deck", os.path.join(args.projeto, "deck.json"))
    print("Capturas em:", capturas)
