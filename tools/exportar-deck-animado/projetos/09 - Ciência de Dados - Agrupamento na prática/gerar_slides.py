"""Gera a pasta project/ do deck "09 - Ciência de Dados - Agrupamento na prática".

Os números vêm de analise.py (a base da aula, as mesmas contas do notebook 09).
Uso (com numpy, pandas, scipy e scikit-learn):
    python gerar_slides.py
Escreve project/deck.json, project/slides/*.html e acrescenta o bloco "deck 09" ao deck.css.
"""
import json
import os
import sys

import numpy as np
from scipy.cluster.hierarchy import dendrogram, fcluster, linkage

import cenas
from analise import calcular

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(AQUI, "project")
SL = os.path.join(PROJ, "slides")
os.makedirs(SL, exist_ok=True)

R = calcular()
FOOT = '<div class="foot"><p class="ft">Ciência de dados · Aprendizado de Máquina</p><p class="pg"></p></div>'
FOOT_D = '<div class="foot foot-dark"><p class="ft">Ciência de dados · Aprendizado de Máquina</p><p class="pg"></p></div>'
SLIDES = {}


def br(v, casas=1):
    s = f"{v:,.{casas}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def slide(id_, cls, corpo, nota, trans=True):
    c = f' class="{cls}"' if cls else ""
    t = ' data-transition="fade"' if trans else ""
    assert len(nota) <= 4000, (id_, len(nota))
    SLIDES[id_] = f'<section id="{id_}"{c}{t}>\n{corpo}\n<aside>{nota}</aside>\n</section>\n'


def svg(w, h, label, corpo, cls="", style=None, extra=""):
    st = style or f"position:absolute;left:0px;top:0px;width:{w}px;height:{h}px"
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c}{extra} aria-label="{label}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'style="{st}" xmlns="http://www.w3.org/2000/svg">{corpo}</svg>')


def frag(kind, idx):
    return f'class="{kind} fragment" data-fragment-index="{idx}"'


# ------------------------------------------------------------------ formas dos grupos
NOMES = ["compra do mês", "dia a dia", "caçador de ofertas", "sumindo"]
ROTULO = {"compra do mês": "Compra do mês", "dia a dia": "Dia a dia", "caçador de ofertas": "Caçador de ofertas", "sumindo": "Sumindo"}
ESTILO = {  # forma, preenchimento, contorno
    "compra do mês": ("circ", "#2942F2", None),
    "dia a dia": ("quad", "#0BF4E3", "#0D24D9"),
    "caçador de ofertas": ("tri", "#E8930C", None),
    "sumindo": ("anel", "none", "#121728"),
}


def forma(kind, x, y, r):
    if kind in ("circ", "anel"):
        return f"M{x - r:.1f} {y:.1f}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0"
    if kind == "quad":
        a = r * 0.9
        return f"M{x - a:.1f} {y - a:.1f}h{2 * a:.1f}v{2 * a:.1f}h{-2 * a:.1f}z"
    if kind == "tri":
        return f"M{x:.1f} {y - r * 1.2:.1f}l{r * 1.15:.1f} {r * 2:.1f}h{-r * 2.3:.1f}z"
    if kind == "x":
        a = r * 0.8
        return f"M{x - a:.1f} {y - a:.1f}l{2 * a:.1f} {2 * a:.1f}M{x + a:.1f} {y - a:.1f}l{-2 * a:.1f} {2 * a:.1f}"
    if kind == "losango":
        a = r * 1.35
        return f"M{x:.1f} {y - a:.1f}l{a:.1f} {a:.1f}l{-a:.1f} {a:.1f}l{-a:.1f} {-a:.1f}z"
    raise ValueError(kind)


def grupo_path(nome, xy, r=8, op=1.0):
    kind, fill, stroke = ESTILO[nome]
    d = "".join(forma(kind, x, y, r - (1 if kind == "anel" else 0)) for x, y in xy)
    if not d:
        return ""
    if kind == "anel":
        return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="3" stroke-opacity="{op}"/>'
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s} fill-opacity="{op}"/>'


def centroide(nome, x, y, r=15):
    kind, fill, stroke = ESTILO[nome]
    f = "#FFFFFF" if kind == "anel" else fill
    return f'<path d="{forma("losango", x, y, r)}" fill="{f}" stroke="#121728" stroke-width="4" stroke-linejoin="round"/>'


def icone(nome, tam=40):
    kind, fill, stroke = ESTILO[nome]
    c = tam / 2
    if kind == "anel":
        p = f'<path d="{forma("anel", c, c, c * 0.62)}" fill="none" stroke="{stroke}" stroke-width="4"/>'
    else:
        s = f' stroke="{stroke}" stroke-width="3"' if stroke else ""
        p = f'<path d="{forma(kind, c, c + (3 if kind == "tri" else 0), c * 0.66)}" fill="{fill}"{s}/>'
    return svg(tam, tam, f"Marcador do grupo {ROTULO[nome]}", p, style=f"display:block;width:{tam}px;height:{tam}px;flex:none")


PERF = {p["nome"]: p for p in R["perfis"]}
GRUPO_NOME = {p["grupo"]: p["nome"] for p in R["perfis"]}

# ------------------------------------------------------------------ CSS do deck 09
CSS = """
/* ---------------------------------------------------------------- deck 09: agrupamento */
.a9-two {display: grid; grid-template-columns: 1fr 1fr; gap: 48px;}
.a9-3 {display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 40px;}
.a9-icard {padding: 24px 32px; gap: 10px;}
.a9-iv {position: relative; width: 456px; height: 200px; flex: none;}
.a9-iv2 {position: relative; width: 456px; height: 160px; flex: none;}
.a9-it {font-size: 26px; line-height: 1.4; color: var(--ag-ink); margin: 0;}
.a9-it b {color: var(--ag-blue-600); font-weight: 700;}
.a9-step {font-size: 24px; font-weight: 700; letter-spacing: 2px; color: var(--ag-blue-600); margin: 0; white-space: nowrap;}
.a9-h {font-size: 32px; font-weight: 600; line-height: 1.2; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a9-loop {display: flex; align-items: center; gap: 24px; padding: 12px 32px; border-radius: 24px; background: var(--ag-tint); box-shadow: 10px 10px 22px rgba(146, 156, 204, 0.5), -10px -10px 22px rgba(255, 255, 255, 0.95); animation: rise 480ms cubic-bezier(.2,.7,.2,1) both, r8neuS 6s ease-in-out infinite alternate; animation-delay: calc(var(--i, 0) * 110ms), 0s;}
.a9-loop x-icon {width: 48px; height: 48px; color: var(--ag-blue-600); flex: none;}
.a9-lt {font-size: 28px; line-height: 1.3; color: var(--ag-ink); margin: 0;}
.a9-lt b {color: var(--ag-blue-600); font-weight: 700;}
.a9-bhead {display: flex; align-items: center; gap: 16px; padding: 0 12px 10px 12px;}
.a9-cmp {display: flex; gap: 40px; align-items: stretch;}
.a9-clients {width: 520px; display: flex; flex-direction: column; gap: 18px;}
.a9-cli {display: grid; grid-template-columns: 64px 1fr; gap: 20px; align-items: center; padding: 14px 24px; border-radius: 22px; background: var(--ag-tint); box-shadow: 10px 10px 22px rgba(146, 156, 204, 0.5), -10px -10px 22px rgba(255, 255, 255, 0.95);}
.a9-cl {width: 64px; height: 64px; border-radius: 32px; background: var(--ag-blue); color: var(--ag-white); font-size: 30px; font-weight: 700; line-height: 64px; text-align: center; margin: 0;}
.a9-cl-c {background: var(--ag-cyan); color: var(--ag-ink);}
.a9-cv {font-size: 26px; line-height: 1.3; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a9-cv b {color: var(--ag-blue-600);}
.a9-pans {flex: 1; display: grid; grid-template-columns: 1fr 1fr; gap: 32px;}
.a9-pan {display: flex; flex-direction: column; gap: 14px; padding: 24px 32px; border-radius: 28px; background: var(--ag-tint); box-shadow: 18px 18px 40px rgba(146, 156, 204, 0.55), -18px -18px 40px rgba(255, 255, 255, 0.95);}
.a9-dr {display: grid; grid-template-columns: 90px 1fr 110px; gap: 14px; align-items: center;}
.a9-dl {font-size: 26px; font-weight: 700; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a9-dt {position: relative; height: 26px; border-radius: 6px; box-shadow: inset 4px 4px 9px rgba(146, 156, 204, 0.45), inset -4px -4px 9px rgba(255, 255, 255, 1);}
.a9-db {position: absolute; left: 0px; top: 0px; height: 26px; border-radius: 6px; background: var(--ag-blue); transform-origin: left center; animation: r8grow 900ms cubic-bezier(.2,.7,.2,1) both; animation-delay: 300ms;}
.a9-db-c {background: var(--ag-cyan);}
.a9-dv {font-size: 26px; font-weight: 700; color: var(--ag-blue-600); margin: 0; white-space: nowrap; text-align: right;}
.a9-verdict {font-size: 26px; line-height: 1.35; color: var(--ag-ink); margin: 0; padding: 12px 18px; border-radius: 16px; box-shadow: inset 4px 4px 9px rgba(146, 156, 204, 0.45), inset -4px -4px 9px rgba(255, 255, 255, 1);}
.a9-verdict b {color: var(--ag-blue-600);}
.a9-ok {background: #CFFCF8; box-shadow: none;}
.a9-panes3 {display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 40px;}
.a9-kp {width: 528px; height: 440px;}
.a9-kx {position: absolute; left: 70px; top: 372px; width: 430px; display: flex; justify-content: space-between;}
.a9-kx p {width: 52px; font-size: 24px; font-weight: 600; color: var(--ag-muted); margin: 0; text-align: center; white-space: nowrap;}
.a9-kv {position: absolute; right: 28px; top: 14px; font-size: 26px; font-weight: 700; line-height: 1.2; color: var(--ag-ink); margin: 0; white-space: nowrap; padding: 2px 14px; border-radius: 18px; background: var(--ag-cyan);}
.a9-ptitle {position: absolute; left: 32px; top: 22px; font-size: 24px; font-weight: 700; letter-spacing: 2px; color: var(--ag-blue); margin: 0; white-space: nowrap;}
.a9-psub {position: absolute; left: 32px; top: 56px; font-size: 24px; color: var(--ag-muted); margin: 0; white-space: nowrap;}
.a9-moons {display: grid; grid-template-columns: 1fr 1fr; gap: 48px;}
.a9-mp {width: 808px; height: 430px;}
.a9-tcard {gap: 0px; padding: 12px 40px;}
.a9-trow {display: grid; grid-template-columns: 330px 170px 200px 260px 150px 1fr; align-items: center; height: 84px; border-top: 1px solid var(--ag-line);}
.a9-trow .r8-th {text-align: center;}
.a9-trow .r8-th:first-child {text-align: left;}
.a9-qrow {display: grid; grid-template-columns: 280px 270px 1fr 210px 270px; align-items: center; column-gap: 24px; min-height: 92px; border-top: 1px solid var(--ag-line);}
.a9-qrow .r8-th {text-align: left;}
.a9-trow.r8-thead, .a9-qrow.r8-thead {border-top: 0; height: 56px; min-height: 56px;}
.a9-qt {font-size: 26px; line-height: 1.3; color: var(--ag-ink); margin: 0;}
.a9-yes {justify-self: start; font-size: 24px; font-weight: 700; padding: 4px 20px; border-radius: 20px; margin: 0; white-space: nowrap; background: var(--ag-cyan); color: var(--ag-ink);}
.a9-no {justify-self: start; font-size: 24px; font-weight: 700; padding: 4px 20px; border-radius: 20px; margin: 0; white-space: nowrap; background: var(--ag-tint); color: var(--ag-blue-600); box-shadow: inset 4px 4px 9px rgba(146, 156, 204, 0.45), inset -4px -4px 9px rgba(255, 255, 255, 1);}
.a9-pcards {display: grid; grid-template-columns: repeat(4, 1fr); gap: 32px;}
.a9-pcards > div {display: flex;}
.a9-pcard {flex: 1; display: flex; flex-direction: column; gap: 10px; padding: 22px 28px; border-radius: 28px; background: var(--ag-tint); box-shadow: 14px 14px 30px rgba(146, 156, 204, 0.5), -12px -12px 26px rgba(255, 255, 255, 0.95); animation: neuBreath 6s ease-in-out infinite alternate;}
.a9-pcard.fx-hi.fragment.visible.current-fragment {background-color: #CFFCF8;}
.a9-phead {display: flex; align-items: center; gap: 14px;}
.a9-ptag {font-size: 26px; font-weight: 700; line-height: 1.2; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a9-pn {font-size: 40px; font-weight: 700; line-height: 1.1; color: var(--ag-blue-600); margin: 0; white-space: nowrap;}
.a9-pm {display: grid; grid-template-columns: 1fr auto; gap: 4px 12px; padding: 10px 0; border-top: 1px solid var(--ag-line); border-bottom: 1px solid var(--ag-line);}
.a9-pml {font-size: 24px; color: var(--ag-muted); margin: 0; white-space: nowrap;}
.a9-pmv {font-size: 24px; font-weight: 700; color: var(--ag-ink); margin: 0; white-space: nowrap; text-align: right;}
.a9-pp {font-size: 24px; line-height: 1.3; color: var(--ag-ink); margin: 0;}
.a9-pa {margin-top: auto; display: flex; flex-direction: column; gap: 4px; padding: 10px 16px; border-radius: 16px; box-shadow: inset 4px 4px 9px rgba(146, 156, 204, 0.45), inset -4px -4px 9px rgba(255, 255, 255, 1);}
.a9-pak {font-size: 24px; font-weight: 700; letter-spacing: 2px; color: var(--ag-blue-600); margin: 0;}
.a9-nrow {display: grid; grid-template-columns: 90px 1fr 300px; gap: 16px; align-items: center; padding: 8px 0px; border-top: 1px solid var(--ag-line);}
.a9-pill {justify-self: end; display: flex; align-items: center; gap: 10px; padding: 4px 18px 4px 10px; border-radius: 24px; background: var(--ag-tint);}
.a9-pill p {font-size: 24px; font-weight: 700; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a9-gl {display: flex; flex-direction: column; gap: 10px;}
.a9-gli {display: grid; grid-template-columns: 40px 1fr auto; gap: 16px; align-items: center; padding: 8px 18px; border-radius: 18px; background: var(--ag-tint); box-shadow: 8px 8px 18px rgba(146, 156, 204, 0.45), -8px -8px 18px rgba(255, 255, 255, 1);}
.a9-glt {font-size: 26px; font-weight: 600; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a9-gln {font-size: 26px; font-weight: 700; color: var(--ag-blue-600); margin: 0; white-space: nowrap;}
.a9-clab {position: absolute; font-size: 24px; font-weight: 700; line-height: 1.2; color: var(--ag-ink); margin: 0; white-space: nowrap; padding: 2px 12px; border-radius: 14px; background: rgba(255, 255, 255, 0.92);}
.a9-dzg {display: grid; grid-template-columns: repeat(4, 1fr); gap: 22px 28px;}
.a9-dz {position: relative; display: flex; flex-direction: column; gap: 6px; padding: 16px 24px; border-radius: 24px; background: var(--ag-tint); box-shadow: 12px 12px 26px rgba(146, 156, 204, 0.5), -10px -10px 22px rgba(255, 255, 255, 0.95); animation: rise 480ms cubic-bezier(.2,.7,.2,1) both, neuBreath 6s ease-in-out infinite alternate; animation-delay: calc(var(--i, 0) * 110ms), calc(var(--i, 0) * -2s);}
.a9-dzn {font-size: 28px; font-weight: 700; line-height: 1.2; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a9-dzt {font-size: 22px; line-height: 1.3; color: var(--ag-ink); margin: 0; padding-right: 8px;}
.a9-dzp {position: absolute; right: 18px; top: 16px; font-size: 20px; font-weight: 700; line-height: 1.2; padding: 3px 14px; border-radius: 16px; margin: 0; white-space: nowrap; background: var(--ag-cyan); color: var(--ag-ink);}
.a9-dzl {grid-template-columns: 1fr; gap: 2px;}
.lg-row.a9-dzl {background: var(--ag-blue); box-shadow: 12px 12px 26px rgba(41, 66, 242, 0.3), -10px -10px 22px rgba(255, 255, 255, 0.95);}
.a9-dzl .lg-line {color: var(--ag-white);}
.a9-dzl .lg-line b {color: var(--ag-cyan);}
.a9-dz-hi {background: var(--ag-blue); box-shadow: 12px 12px 26px rgba(41, 66, 242, 0.35), -10px -10px 22px rgba(255, 255, 255, 0.95);}
.a9-dz-hi .a9-dzn, .a9-dz-hi .a9-dzt {color: var(--ag-white);}
.a9-dsi {padding: 16px 32px; border-radius: 24px; background: var(--ag-blue); color: var(--ag-white); box-shadow: 12px 12px 26px rgba(41, 66, 242, 0.3), -10px -10px 22px rgba(255, 255, 255, 0.95);}
.a9-dsi b {color: var(--ag-cyan);}
.a9-dsrow {display: grid; grid-template-columns: 270px 1fr 110px 150px 320px; column-gap: 24px; align-items: center; height: 37px; border-top: 1px solid var(--ag-line);}
.a9-dsrow.r8-thead {border-top: 0; height: 46px;}
.a9-dsrow .r8-th {text-align: center;}
.a9-dsrow .r8-th:first-child, .a9-dsrow .r8-th:nth-child(2) {text-align: left;}
.a9-dsrow .r8-tm {font-size: 24px;}
.a9-dsb {display: flex; align-items: center; gap: 18px;}
.a9-dst {flex: 1; height: 18px;}
.a9-dst .a9-db {height: 18px;}
.a9-dsv {width: 80px; font-size: 24px; font-weight: 700; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a9-dsk {font-size: 24px; font-weight: 600; color: var(--ag-ink); margin: 0; text-align: center; white-space: nowrap;}
.a9-dsr {justify-self: center; width: fit-content; margin: 0 auto; font-size: 22px; font-weight: 700; line-height: 1.2; padding: 2px 16px; border-radius: 16px; white-space: nowrap; background: var(--ag-warn-soft); color: var(--ag-ink); animation: a9ruido 1.6s ease-in-out infinite alternate;}
.a9-ds0 {font-size: 22px; color: var(--ag-muted); margin: 0; text-align: center; white-space: nowrap;}
@keyframes a9ruido { from { box-shadow: 0 0 0 0 rgba(232, 147, 12, 0); } to { box-shadow: 0 0 0 6px rgba(232, 147, 12, 0.35); } }
.a9-m4 {display: grid; grid-template-columns: repeat(4, 1fr); gap: 24px;}
.a9-mc {display: flex; flex-direction: column; gap: 8px; padding: 18px 22px; border-radius: 26px; background: var(--ag-tint); box-shadow: 14px 14px 30px rgba(146, 156, 204, 0.5), -12px -12px 26px rgba(255, 255, 255, 0.95); animation: rise 480ms cubic-bezier(.2,.7,.2,1) both, neuBreath 6s ease-in-out infinite alternate; animation-delay: calc(var(--i, 0) * 110ms), calc(var(--i, 0) * -2s);}
.a9-mn {font-size: 24px; font-weight: 700; letter-spacing: 1px; color: var(--ag-blue-600); margin: 0; white-space: nowrap;}
.a9-mtag {font-size: 24px; font-weight: 600; line-height: 1.2; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a9-mv {position: relative; width: 354px; height: 116px; margin: 4px 0px;}
.a9-mt {font-size: 22px; line-height: 1.3; color: var(--ag-ink); margin: 0; min-height: 86px;}
.a9-mt b {color: var(--ag-blue-600); font-weight: 700;}
.a9-me {margin-top: auto; display: flex; flex-direction: column; gap: 6px; padding: 14px 18px; border-radius: 18px; background: var(--ag-blue); box-shadow: 8px 8px 18px rgba(41, 66, 242, 0.3), -6px -6px 14px rgba(255, 255, 255, 0.95);}
.a9-mel {font-size: 18px; font-weight: 700; letter-spacing: 2px; color: var(--ag-cyan); margin: 0; white-space: nowrap;}
.a9-met {font-size: 22px; line-height: 1.3; color: var(--ag-white); margin: 0; min-height: 57px;}
.a9-met b {color: var(--ag-cyan); font-weight: 700;}
.a9-mev {align-self: flex-start; font-size: 22px; font-weight: 700; line-height: 1.2; padding: 3px 16px; border-radius: 16px; margin: 0; white-space: nowrap; background: var(--ag-cyan); color: var(--ag-ink);}
"""

# ================================================================== 1. capa
slide("cover", "cover",
      cenas.embed(1000, 60, 880, 960, cenas.CAPA)
      + '\n<p class="eyebrow rise">CIÊNCIA DE DADOS - APRENDIZADO DE MÁQUINA</p>'
      + '\n<h1 class="display rise" style="--i:1">Agrupamento na prática</h1>'
      + '\n<p class="pill pill-cyan rise" style="--i:2">Aula 09</p>\n' + FOOT_D,
      "Abertura da aula 09, agrupamento na prática. A animação é o K-means de verdade, calculado ao vivo: 160 clientes em três "
      "dimensões. Quatro centróides, os losangos, começam em clientes sorteados. A cada etapa, cada cliente pega a cor do centróide "
      "mais perto, e cada centróide anda para o meio do seu grupo. Quando os centróides param de se mexer, o método convergiu, e a "
      "animação recomeça. Ninguém disse a nenhum cliente a que grupo ele pertence: o modelo descobre os grupos sozinho. É disso que "
      "a aula trata.", trans=True)

# ================================================================== 2. quiz (revisão da aula 08)
QZ = [
    ("Qual destas perguntas é uma tarefa de regressão?",
     ["Este cliente vai abandonar?", "Quanto este cliente vai gastar por mês?", "Este e-mail é spam?", "Qual é o canal preferido do cliente?"], 1,
     "A regressão responde um número numa escala contínua, como o gasto em R$. As outras respondem uma classe: são classificação."),
    ("Na reta ŷ = β₀ + β₁·x, o β₁ (inclinação) diz:",
     ["Onde a reta corta o eixo y", "O erro médio do modelo", "Quanto ŷ muda a cada unidade a mais de x", "Quantas colunas o modelo usa"], 2,
     "β₁ é a inclinação: na aula 08, cada pessoa a mais na família somava cerca de R$ 104 ao gasto do mês."),
    ("A descida do gradiente para quando:",
     ["O MSE para de mudar: convergiu", "O MSE chega a zero", "Acabam os dados de treino", "A reta fica na horizontal"], 0,
     "A cada passo o erro cai menos. Quando ele quase não muda mais, os coeficientes chegaram ao lugar de menor erro."),
    ("Por que o Pipeline aprende medianas e escalas só no treino?",
     ["Para treinar mais rápido", "Para nada do teste vazar para o treino", "Para criar mais colunas", "Porque o teste não tem lacunas"], 1,
     "Se o teste ajudasse a calcular a mediana ou a escala, a nota do teste ficaria otimista: o modelo teria espiado a prova."),
    ("O modelo salvo com joblib serve para:",
     ["Prever clientes novos sem treinar de novo", "Apagar a base de treino", "Desenhar os gráficos", "Aumentar o R² do teste"], 0,
     "O arquivo guarda o pré-processamento e o modelo treinados: quem o carrega só chama o predict."),
]
qz_svg = open(os.path.join(AQUI, "..", "08 - Ciência de Dados - Regressão na prática", "project", "slides", "quiz.html"), encoding="utf-8").read()
qz_svg = qz_svg[qz_svg.index('<div class="qz-ncard'):qz_svg.index('<div style="position:absolute;left:1328px')]
partes = []
for n, (q, ops, ok, exp) in enumerate(QZ):
    fi = 2 * n + 1
    opts = "".join(f'<div class="qz-opt" style="left:64px;top:{242 + 98 * j}px;width:1216px;height:84px"><div class="qz-l"><p class="qz-lt">{"ABCD"[j]}</p></div><p class="qz-ot">{o}</p></div>' for j, o in enumerate(ops))
    partes.append(f'<div class="qz-card fragment" data-fragment-index="{fi}" style="left:288px;top:128px;width:1344px;height:792px"><p class="qz-k" style="left:64px;top:40px;width:1216px">PERGUNTA {n + 1} DE 5</p><p class="qz-q" style="left:64px;top:92px;width:1216px">{q}</p>{opts}</div>'
                  f'<div class="qz-ok fragment" data-fragment-index="{fi + 1}" style="left:352px;top:{370 + 98 * ok}px;width:1216px;height:84px"><div class="qz-okl"><x-icon name="Check"></x-icon></div><p class="qz-okt">{ops[ok]}</p></div>'
                  f'<p class="qz-exp fragment" data-fragment-index="{fi + 1}" style="left:352px;top:776px;width:1216px"><b>Resposta: {"ABCD"[ok]}.</b> {exp}</p>')
slide("quiz", "es-neu",
      qz_svg + '<div style="position:absolute;left:1328px;top:400px;width:464px;display:flex;flex-direction:column;gap:32px">\n'
      '<p class="es-grp-n rise" style="--i:2">Revisão de<br><b>regressão</b></p>\n'
      '<p class="es-grp-s rise" style="--i:3">Cinco perguntas sobre a aula anterior. Avance para abrir cada pergunta e, depois, a resposta.</p>\n'
      '<div class="rise" style="--i:4"><div class="es-btn2"><p class="es-btn2-t qz-go">Quiz</p><x-icon class="qz-play" name="Play"></x-icon></div></div>\n</div>\n'
      '<div class="es-head rise" style="--i:0"><p class="eyebrow">AQUECIMENTO</p><h2 class="title">Quiz de<br><span class="hl">revisão</span></h2></div>\n'
      + FOOT + '\n<div class="qz-dim fragment" data-fragment-index="1"></div>\n' + "".join(partes),
      "Quiz de aquecimento sobre a aula anterior, regressão na prática, com cinco perguntas. Cada avanço abre uma pergunta em um modal "
      "sobre o slide; deixe a turma responder (A, B, C ou D) e avance de novo para destacar a alternativa correta com a explicação. "
      "Respostas: 1 B (regressão prevê um número, como o gasto), 2 C (β₁ é a inclinação: quanto ŷ muda a cada unidade de x), 3 A (a "
      "descida do gradiente para quando o MSE para de mudar), 4 B (o Pipeline aprende só no treino para nada do teste vazar), 5 A (o "
      "modelo salvo prevê clientes novos sem treinar de novo). Hoje a pergunta muda: não há gasto nem classe para prever, e sim grupos "
      "para descobrir.")

# ================================================================== 3. pergunta de partida
mao = R["mao"]
P2 = np.array(mao["pontos"])
fin = mao["hist"][-1]
# a qual grupo nomeado cada grupo da mão corresponde (pelo centro em visitas e ticket)
ref = {n: (PERF[n]["visitas_mes"], PERF[n]["ticket_medio"]) for n in NOMES}
MAO_NOME = {}
for k, (cv, ct) in enumerate(fin["centros"]):
    MAO_NOME[k] = min(NOMES, key=lambda n: ((cv - ref[n][0]) / 6) ** 2 + ((ct - ref[n][1]) / 170) ** 2)
assert len(set(MAO_NOME.values())) == 4, MAO_NOME


def sx(v, x0=60, x1=1604, vmax=20):
    return x0 + (x1 - x0) * v / vmax


def sy(v, y0=172, y1=12, vmax=800):
    return y0 + (y1 - y0) * v / vmax


import pandas as pd
from sklearn.cluster import KMeans
from analise import BASE, COMPORTAMENTO, preprocessador
_df = pd.read_csv(BASE)
_lab = KMeans(n_clusters=4, n_init=10, random_state=42).fit_predict(preprocessador().fit_transform(_df[COMPORTAMENTO]))
assert all(int((_lab == p["grupo"]).sum()) == p["clientes"] for p in R["perfis"])
_rng = np.random.default_rng(9)
_idx = _rng.choice(len(_df), 260, replace=False)
_vis = _df["visitas_mes"].to_numpy()[_idx] + _rng.uniform(-0.38, 0.38, 260)
_tic = _df["ticket_medio"].fillna(_df["ticket_medio"].median()).clip(upper=780).to_numpy()[_idx]


def sy2(t):
    return 168 - 150 * (t / 800) ** 0.5


pts = [(sx(min(v, 20)), sy2(t)) for v, t in zip(_vis, _tic)]
_g = [GRUPO_NOME[int(g)] for g in _lab[_idx]]
base = f'<path d="M40 176 H1624" stroke="#D5DAEE" stroke-width="3"/><path d="{"".join(forma("circ", x, y, 7) for x, y in pts)}" fill="#8F97B3" fill-opacity="0.7"/>'
cor = "".join(grupo_path(n, [pts[i] for i in range(len(pts)) if _g[i] == n], r=8) for n in NOMES)
cen = "".join(centroide(n, sx(PERF[n]["visitas_mes"]), sy2(PERF[n]["ticket_medio"]), 14) for n in NOMES)
slide("pergunta", "statement-slide neu",
      '<p class="eyebrow rise">PERGUNTA DE PARTIDA</p>\n'
      '<h2 class="statement rise" style="--i:1">Que tipos de cliente<br><span class="hl">a loja tem?</span></h2>\n'
      '<div class="st-strip rise" style="--i:2">'
      + svg(1664, 180, f"{len(pts)} clientes sem rótulo: visitas por mês no eixo horizontal e ticket médio no vertical, em escala de raiz", base)
      + svg(1664, 180, "Os mesmos clientes, agora com a forma e a cor do grupo que o modelo achou", cor, cls="fx-in fragment", extra=' data-fragment-index="1"')
      + svg(1664, 180, "Os quatro centróides, um losango no meio de cada grupo", cen, cls="fx-in fragment", extra=' data-fragment-index="2"')
      + '\n<p class="r8-scap fx-now fragment" data-fragment-index="1">Ninguém disse os grupos: o modelo achou <b>4</b> sozinho, só pelo comportamento</p>'
      '\n<p class="r8-scap fx-in fragment" data-fragment-index="2">Cada grupo tem um <b>centro</b> e pede uma ação diferente. Quem são eles?</p>\n</div>\n' + FOOT,
      f"Pergunta que guia a aula. Nas aulas 06 e 08, cada exemplo trazia a resposta certa: o cliente abandonou ou não; quanto ele "
      f"gastou. Hoje não há resposta nenhuma. A faixa mostra {len(pts)} dos 2.000 clientes da base: visitas por mês na horizontal e "
      f"ticket médio (R$ por compra) na vertical, todos cinza, sem rótulo. No primeiro clique, o modelo de agrupamento pinta cada "
      f"cliente com a forma e a cor de um grupo: ninguém disse quais eram os grupos, ele achou quatro sozinho, só olhando o "
      f"comportamento. No segundo, aparecem os centros de cada grupo, os centróides. Quem são esses quatro tipos de cliente e o que a "
      f"loja faz com cada um? É o que a aula constrói. No fim, um cliente novo vai receber o seu grupo.")

# ================================================================== 4. agenda
AG = ["Introdução", "K-means", "Outros algoritmos", "Agrupamento na prática", "Encerramento"]
slide("agenda", "on-panel",
      '<div class="panel-left fade"></div>\n<div class="split split-panel">\n<h2 class="title rise">Agenda<br><span class="hl">da aula</span></h2>\n<div class="rows">\n'
      + "\n".join(f'<div class="row rise" style="--i:{i + 1}"><p class="num">{i + 1:02d}</p><p class="txt">{t}</p></div>' for i, t in enumerate(AG))
      + '\n</div>\n</div>\n' + FOOT,
      "Roteiro da aula 09: introdução (aprender sem resposta certa e a base da aula), K-means (as duas regras, as etapas até convergir, "
      "a padronização e quantos grupos escolher), outros algoritmos (o hierárquico e o DBSCAN), agrupamento na prática (o pipeline do "
      "notebook, a comparação, os perfis dos grupos e um cliente novo) e, no fim, o encerramento com o resumo, as dúvidas e a prática.",
      trans=False)


def divisor(id_, num, titulo, sub, cena, nota, still=2):
    slide(id_, "divider", cenas.embed(940, 120, 880, 840, cena, still)
          + f'\n<p class="divnum rise">{num}</p>\n<h2 class="divtitle rise" style="--i:1">{titulo}</h2>\n<p class="divsub rise" style="--i:2">{sub}</p>\n' + FOOT_D, nota)


# ================================================================== 5. divisória 01
divisor("sec-introducao", "01", "Introdução", "Quando não há resposta certa, o modelo procura grupos", cenas.INTRO,
        "Início da introdução. Na animação, 120 clientes começam espalhados e cinza, sem rótulo nenhum. Aos poucos, os parecidos se "
        "aproximam e cada grupo ganha uma cor; depois eles se espalham de novo. É a ideia do agrupamento: ninguém dá a resposta, o "
        "modelo descobre quem se parece com quem.", still=6)

# ================================================================== 6. com ou sem resposta
balde = open(os.path.join(AQUI, "..", "08 - Ciência de Dados - Regressão na prática", "project", "slides", "intro-tarefa.html"), encoding="utf-8").read()
balde = balde[balde.index('<svg aria-label="Dois baldes'):balde.index('</svg>', balde.index('<svg aria-label="Dois baldes')) + 6]
balde = balde.replace("width:720px", "width:456px").replace('width="720"', 'width="456"').replace('viewBox="0 0 720 200"', 'viewBox="132 0 456 200"')
# pontos que se juntam: 3 grupos de 7, cada ponto vai de um lugar espalhado até o seu grupo e volta
rng = np.random.default_rng(3)
cg = [(110, 70), (330, 60), (230, 150)]
cor3 = ["#2942F2", "#E8930C", "#0BF4E3"]
TRC3 = ["", "", ' stroke="#0D24D9" stroke-width="2"']
juntar = ""
for k, (cx, cy) in enumerate(cg):
    for j in range(7):
        ex, ey = rng.uniform(30, 426), rng.uniform(20, 180)
        fx_, fy_ = cx + rng.normal(0, 16), cy + rng.normal(0, 12)
        dx, dy = ex - fx_, ey - fy_
        juntar += (f'<path d="{forma("circ", fx_, fy_, 9)}" fill="{cor3[k]}"{TRC3[k]} fill-opacity="0.9"><animateTransform attributeName="transform" type="translate" '
                   f'values="{dx:.0f} {dy:.0f};{dx:.0f} {dy:.0f};0 0;0 0;0 0;{dx:.0f} {dy:.0f}" dur="8s" begin="0s" repeatCount="indefinite"/></path>')
for k, (cx, cy) in enumerate(cg):
    juntar += (f'<ellipse cx="{cx}" cy="{cy}" rx="62" ry="48" fill="none" stroke="#0BF4E3" stroke-width="5" stroke-dasharray="10 8">'
               f'<animate attributeName="opacity" values="0;0;0;1;1;0" dur="8s" begin="0s" repeatCount="indefinite"/></ellipse>')
slide("intro-tarefa", "neu",
      '<div class="es-toprow"><h2 class="title rise">Com resposta<br><span class="hl">ou sem resposta?</span></h2><p class="es-lead-r rise" style="--i:1">Até aqui, todo exemplo trazia a resposta certa (y). No <b>agrupamento</b> não há y: o modelo procura quem se parece com quem.</p></div>\n'
      '<div class="r8-two">\n'
      '<div class="r8-card rise" style="--i:2"><p class="lp-tag">SUPERVISIONADO</p><h3 class="r8-q">Vai abandonar? Quanto vai gastar?</h3>'
      f'<div class="a9-iv">{balde}<p class="r8-vl" style="left:18px;top:120px;width:200px">Sim</p><p class="r8-vl" style="left:238px;top:120px;width:200px">Não</p></div>'
      '<p class="r8-t">Cada exemplo traz a <b>resposta</b> (y), e o modelo aprende a acertá-la: classificação (aula 06) e regressão (aula 08).</p></div>\n'
      '<div class="r8-card rise" style="--i:3"><p class="lp-tag">NÃO SUPERVISIONADO</p><h3 class="r8-q">Que tipos de cliente existem?</h3>'
      f'<div class="a9-iv">{svg(456, 200, "Pontos espalhados se juntam em três grupos, que ganham um contorno ciano, e depois se espalham de novo", juntar)}</div>'
      '<p class="r8-t">Não há resposta: o modelo junta os clientes <b>parecidos</b> em grupos. Métricas: inércia, silhueta e Davies-Bouldin (aula 07).</p></div>\n'
      '</div>\n'
      '<div class="lg-row lg-neu rise" style="--i:4"><p class="lg-line"><b>y</b> (variável alvo) = a resposta certa; aqui, ela não existe</p><p class="lg-line"><b>grupo</b> (<i>cluster</i>) = clientes parecidos entre si</p><p class="lg-line"><b>Também é agrupamento:</b> notícias por assunto</p><p class="lg-line"><b>Na segurança:</b> acessos parecidos numa rede</p></div>\n'
      + FOOT,
      "Até agora, o aprendizado foi supervisionado: cada exemplo da base trazia a resposta certa, o y. Na classificação (aula 06), a "
      "resposta era uma classe, como abandonar ou não; a bolinha cai num balde. Na regressão (aula 08), um número, como o gasto. Hoje "
      "a tarefa é outra: agrupamento, ou clusterização, do inglês clustering. É aprendizado não supervisionado: não existe coluna de "
      "resposta. O modelo só olha as colunas e junta os clientes parecidos; na animação, os pontos espalhados se aproximam e ganham um "
      "contorno de grupo. Como não há resposta, não dá para medir acerto: as métricas medem se os grupos são compactos e bem separados, "
      "como a inércia, a silhueta e o índice de Davies-Bouldin, vistos na aula 07. Outros exemplos: separar notícias por assunto e, na "
      "segurança, juntar os acessos parecidos de uma rede para enxergar os que fogem do padrão.")

# ================================================================== 7. a base
lac = R["lacunas"]


def brow(nome, tag, desc, hi=False, ok=False):
    return (f'<div class="r8-brow{" r8-brow-y" if hi else ""}"><p class="r8-bn">{nome}</p><p class="tb-tag{" tb-tag-ok" if ok else ""}">{tag}</p>'
            f'<p class="r8-bd">{desc}</p></div>')


slide("intro-base", "neu",
      f'<div class="es-toprow"><h2 class="title rise">A base<br><span class="hl">da aula</span></h2><p class="es-lead-r rise" style="--i:1"><b>clientes_supermercado_segmentos_2025.csv</b>: {br(R["n"], 0)} clientes simulados de um supermercado de Fortaleza e região, <b>sem nenhuma coluna de grupo</b>.</p></div>\n'
      '<div class="r8-two">\n'
      '<div class="r8-card r8-bcard rise" style="--i:2"><div class="a9-bhead"><p class="lp-tag">ENTRAM NO AGRUPAMENTO</p></div>'
      + brow("visitas_mes", "discreta", "compras por mês, em média")
      + brow("ticket_medio", "contínua", f"R$ por compra · {lac['ticket_medio']} lacunas · erros de digitação")
      + brow("dias_ultima_compra", "discreta", "dias desde a última compra (recência)")
      + brow("pct_promocao", "contínua", f"% do valor comprado em promoção · {lac['pct_promocao']} lacunas")
      + brow("grupo", "não existe", "é o que o modelo vai descobrir", hi=True, ok=True)
      + '</div>\n<div class="r8-card r8-bcard rise" style="--i:3"><div class="a9-bhead"><p class="lp-tag">DESCREVEM OS GRUPOS DEPOIS</p></div>'
      + brow("idade · tamanho_familia", "discretas", "anos de idade · pessoas na casa")
      + brow("renda_mensal", "contínua", f"renda informada, em R$ · {lac['renda_mensal']} lacunas")
      + brow("distancia_km", "contínua", "km de casa até a loja")
      + brow("localidade · canal", "nominais", "cidade · onde mais compra (Loja, App, Site, WhatsApp)")
      + brow("cliente_id", "identificador", "só identifica o cliente: fica de fora")
      + '</div>\n</div>\n' + FOOT,
      f"A base da aula, no notebook: clientes_supermercado_segmentos_2025.csv, com 2.000 clientes simulados e 11 colunas. Não existe "
      f"nenhuma coluna de grupo: é o modelo que vai descobrir os grupos. Quatro colunas de comportamento entram no agrupamento: quantas "
      f"vezes o cliente vem por mês, quanto gasta por compra (o ticket médio), há quantos dias foi a última compra (a recência) e que "
      f"parte da compra é de promoção. As outras colunas, de perfil, ficam de fora do agrupamento e servem para descrever os grupos "
      f"depois: idade, tamanho da família, renda, distância, cidade e canal. Agrupar pelo comportamento e descrever pelo perfil é uma "
      f"escolha comum em segmentação de clientes. A base vem com problemas de propósito: {lac['ticket_medio']} tickets, "
      f"{lac['pct_promocao']} percentuais de promoção e {lac['renda_mensal']} rendas faltando, e alguns tickets digitados sem a "
      f"vírgula, como R$ {br(R['ticket_top'][0], 2)}. O pipeline da parte prática cuida disso.")

# ================================================================== 8. divisória 02
divisor("sec-kmeans", "02", "K-means", "Cada cliente vai para o centro mais perto, e o centro vai para o meio do seu grupo", cenas.KMEANS,
        "Início do K-means. Na animação, 90 clientes estão no chão e três quiosques, as hastes ciano, começam em lugares ruins. A cada "
        "etapa, cada cliente se liga ao quiosque mais perto e cada quiosque anda para o meio dos seus clientes. Quando eles param de "
        "andar, o método convergiu. O contador no alto mostra a etapa.", still=8)

# ================================================================== 9. K-means em duas regras (ELI5)
rng = np.random.default_rng(5)
blob = [(110, 120), (330, 80), (240, 160)]
pp = [(cx + rng.normal(0, 26), cy + rng.normal(0, 18)) for cx, cy in blob for _ in range(6)]
pp = [(min(430, max(26, x)), min(186, max(16, y))) for x, y in pp]
cores = ["#2942F2", "#E8930C", "#0BF4E3"]
TRC = ['', '', ' stroke="#0D24D9" stroke-width="2"']
# card 1: escolher k e sortear
c1 = f'<path d="{"".join(forma("circ", x, y, 8) for x, y in pp)}" fill="#8F97B3" fill-opacity="0.8"/>'
for k, (x, y) in enumerate([(200, 60), (250, 90), (300, 50)]):
    c1 += (f'<g><path d="{forma("losango", x, y, 13)}" fill="{cores[k]}" stroke="#121728" stroke-width="4"/>'
           f'<animateTransform attributeName="transform" type="translate" values="0 -40;0 -40;0 0;0 0;0 0;0 0" dur="6s" begin="{k * 0.4:.1f}s" repeatCount="indefinite"/></g>')
# card 2: atribuir (linhas até o centróide mais perto)
cent = [(200, 60), (250, 90), (300, 50)]
lin, dots = "", {0: [], 1: [], 2: []}
for x, y in pp:
    k = int(np.argmin([(x - a) ** 2 + (y - b) ** 2 for a, b in cent]))
    lin += f"M{x:.1f} {y:.1f}L{cent[k][0]} {cent[k][1]}"
    dots[k].append((x, y))
c2 = (f'<path d="{lin}" stroke="#0BF4E3" stroke-width="3"><animate attributeName="opacity" values="0.2;1;1;0.2" dur="3s" begin="0s" repeatCount="indefinite"/></path>'
      + "".join(f'<path d="{"".join(forma("circ", x, y, 8) for x, y in dots[k])}" fill="{cores[k]}"{TRC[k]} fill-opacity="0.9"/>' for k in range(3))
      + "".join(f'<path d="{forma("losango", x, y, 13)}" fill="{cores[k]}" stroke="#121728" stroke-width="4"/>' for k, (x, y) in enumerate(cent)))
# card 3: atualizar (cada centróide vai para a média do grupo)
c3 = "".join(f'<path d="{"".join(forma("circ", x, y, 8) for x, y in dots[k])}" fill="{cores[k]}"{TRC[k]} fill-opacity="0.9"/>' for k in range(3))
for k, (x, y) in enumerate(cent):
    mx, my = np.mean([p[0] for p in dots[k]]), np.mean([p[1] for p in dots[k]])
    c3 += (f'<path d="M{x} {y}L{mx:.1f} {my:.1f}" stroke="#121728" stroke-width="3" stroke-dasharray="6 6" opacity="0.5"/>'
           f'<g transform="translate({mx - x:.1f} {my - y:.1f})"><path d="{forma("losango", x, y, 13)}" fill="{cores[k]}" stroke="#121728" stroke-width="4"/>'
           f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;{mx - x:.1f} {my - y:.1f};{mx - x:.1f} {my - y:.1f};{mx - x:.1f} {my - y:.1f};0 0" dur="5s" begin="0s" repeatCount="indefinite"/></g>')


def icard(i, passo, titulo, vis, texto, label):
    return (f'<div class="r8-card a9-icard rise" style="--i:{i}"><p class="a9-step">{passo}</p><h3 class="a9-h">{titulo}</h3>'
            f'<div class="a9-iv2">{svg(456, 200, label, vis, style="position:absolute;left:0px;top:0px;width:456px;height:160px")}</div><p class="a9-it">{texto}</p></div>')


slide("km-ideia", "neu",
      '<div class="es-toprow"><h2 class="title rise">K-means<br><span class="hl">em duas regras</span></h2><p class="es-lead-r rise" style="--i:1">Como espalhar <b>quiosques na Praia do Futuro</b>: cada banhista vai ao quiosque mais perto, e cada quiosque se muda para o meio dos seus banhistas.</p></div>\n'
      '<div class="a9-3">\n'
      + icard(2, "PASSO 0", "Escolher k e sortear", c1, "Você escolhe <b>k</b>. Os <b>k</b> centróides começam sorteados.", "Três losangos caem em lugares sorteados entre os pontos cinza")
      + icard(3, "REGRA 1", "Atribuir", c2, "Cada cliente vai para o <b>centróide mais perto</b> e pega a cor dele.", "Linhas ciano ligam cada ponto ao losango mais perto")
      + icard(4, "REGRA 2", "Atualizar", c3, "Cada centróide se muda para a <b>média</b> dos clientes do seu grupo.", "Cada losango anda até o meio dos pontos da sua cor")
      + '\n</div>\n<div class="a9-loop" style="--i:5"><svg aria-label="Setas em círculo: repetir" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#0D24D9" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" style="flex:none" xmlns="http://www.w3.org/2000/svg"><path d="M21 12a9 9 0 0 0-15.5-6.2L3 8"/><path d="M3 3v5h5"/><path d="M3 12a9 9 0 0 0 15.5 6.2L21 16"/><path d="M21 21v-5h-5"/></svg><p class="a9-lt">Repete as regras 1 e 2 até <b>ninguém trocar de grupo</b>: os centróides param e o método <b>convergiu</b>.</p></div>\n'
      '<div class="lg-row lg-neu rise" style="--i:6"><p class="lg-line"><b>K-means</b> (<i>k-means</i>) = k médias: um centro por grupo</p><p class="lg-line"><b>k</b> = número de grupos, escolhido antes de treinar</p><p class="lg-line"><b>centróide</b> (◆) = o ponto médio de um grupo</p><p class="lg-line"><b>inércia</b> = soma das distâncias² até o centróide</p></div>\n'
      + FOOT,
      "O K-means em linguagem de criança. Imagine a Praia do Futuro com três quiosques e muitos banhistas. Passo 0: você decide quantos "
      "quiosques quer, o k, e eles começam em lugares sorteados. Regra 1, atribuir: cada banhista vai ao quiosque mais perto, e as linhas "
      "ciano mostram essa escolha. Regra 2, atualizar: cada quiosque se muda para o meio dos seus banhistas, a média das posições. Com os "
      "quiosques em lugares novos, alguns banhistas passam a ter outro quiosque mais perto e trocam. Repete as duas regras até ninguém "
      "trocar: os quiosques param, e o método convergiu. Em dados, o banhista é o cliente, a posição são as colunas e o quiosque é o "
      "centróide, desenhado como losango. O nome vem daí: k médias. A inércia, a soma das distâncias ao quadrado de cada cliente até o "
      "seu centróide, só cai a cada etapa.")

# ================================================================== 10. K-means etapa por etapa
H = mao["hist"]
NE = len(H)
trocas = [None] + [int(np.sum(np.array(H[i]["grupo"]) != np.array(H[i - 1]["grupo"]))) for i in range(1, NE)]


def cx_(v):
    return 110 + 620 * v / 20


def cy_(v):
    return 690 - 630 * v / 800


SVGP = [(cx_(v), cy_(t)) for v, t in P2]
grid = "".join(f'<path d="M110 {cy_(t):.1f} H730" stroke="#D5DAEE" stroke-width="2"/>' for t in (200, 400, 600, 800))
base_chart = svg(760, 792, f"{len(P2)} clientes sorteados da base", '<path d="M110 60 V690 H730" fill="none" stroke="#121728" stroke-width="3"/>' + grid)
camadas = ""
for e, h in enumerate(H):
    corpo = "".join(grupo_path(MAO_NOME[k], [SVGP[i] for i in range(len(SVGP)) if h["grupo"][i] == k], r=8, op=0.9) for k in range(4))
    if e > 0:
        corpo += "".join(f'<path d="M{cx_(a[0]):.1f} {cy_(a[1]):.1f}L{cx_(b[0]):.1f} {cy_(b[1]):.1f}" stroke="#121728" stroke-width="3" stroke-dasharray="7 6"/>'
                         f'<path d="{forma("losango", cx_(a[0]), cy_(a[1]), 10)}" fill="none" stroke="#121728" stroke-width="2" stroke-dasharray="4 4"/>'
                         for a, b in zip(H[e - 1]["centros"], h["centros"]))
    corpo += "".join(centroide(MAO_NOME[k], cx_(c[0]), cy_(c[1]), 15) for k, c in enumerate(h["centros"]))
    kind = "fx-out" if e == 0 else ("fx-in" if e == NE - 1 else "fx-now")
    idx = max(1, e)
    camadas += svg(760, 792, f"Etapa {e + 1} de {NE}: grupos e centróides", corpo, cls=f"{kind} fragment", extra=f' data-fragment-index="{idx}"')
eixos = ("".join(f'<p class="r8-ax" style="left:{cx_(v) - 30:.1f}px;top:702px;width:60px;text-align:center">{v}</p>' for v in (0, 5, 10, 15, 20))
         + "".join(f'<p class="r8-ax" style="left:6px;top:{cy_(t) - 15:.1f}px;width:92px;text-align:right">{br(t, 0)}</p>' for t in (0, 200, 400, 600, 800)))
# curva da inércia
inr = [h["inercia"] for h in H]


def ix(e):
    return 30 + 270 * e / (NE - 1)


def iy(v):
    return 230 - 200 * v / inr[0]


curva = svg(320, 250, "A inércia a cada etapa: cai rápido e depois fica plana",
            '<path d="M20 10 V230 H310" fill="none" stroke="#121728" stroke-width="3"/>'
            f'<path d="M{" L".join(f"{ix(e):.1f} {iy(v):.1f}" for e, v in enumerate(inr))}" fill="none" stroke="#2942F2" stroke-width="4"/>'
            f'<path d="{"".join(forma("circ", ix(e), iy(v), 5) for e, v in enumerate(inr))}" fill="#2942F2"/>',
            style="position:absolute;left:520px;top:0px;width:320px;height:250px")
pontos_c = "".join(svg(320, 250, f"Etapa {e + 1}: o ponto na curva da inércia", f'<path d="{forma("circ", ix(e), iy(v), 11)}" fill="#0BF4E3" stroke="#0D24D9" stroke-width="4"/>',
                       cls=("fx-out" if e == 0 else ("fx-in" if e == NE - 1 else "fx-now")) + " fragment", extra=f' data-fragment-index="{max(1, e)}"',
                       style="position:absolute;left:520px;top:0px;width:320px;height:250px") for e, v in enumerate(inr))
TXT = []
for e, h in enumerate(H):
    if e == 0:
        big, s1 = "Sorteio", "4 centróides em clientes sorteados"
        s2 = "Cada cliente vai para o mais perto"
    elif e == NE - 1:
        big, s1 = f"iteração {e}", "0 clientes trocaram de grupo"
        s2 = "Os centróides pararam: convergiu!"
    else:
        big, s1 = f"iteração {e}", f"{trocas[e]} cliente{'s' if trocas[e] != 1 else ''} trocaram de grupo"
        s2 = ["Os centróides vão para a média", "Os grupos se acomodam", "Cada vez mexe menos", "Quase parado", "Último ajuste"][min(e - 1, 4)]
    kind = "fx-out" if e == 0 else ("fx-in" if e == NE - 1 else "fx-now")
    TXT.append(f'<div class="r8-etx {kind} fragment" data-fragment-index="{max(1, e)}"><p class="r8-k">ETAPA {e + 1} DE {NE}</p><p class="r8-big">{big}</p>'
               f'<p class="r8-v">{s1}</p><p class="r8-v">Inércia = {br(h["inercia"], 1)}</p><p class="r8-s">{s2}</p></div>')
slide("km-etapas", "",
      '<div class="vz-split">\n<div class="vz-info"><h2 class="title rise">K-means,<br><span class="hl">etapa por etapa</span></h2>\n'
      f'<div class="r8-gd rise" style="--i:1">{"".join(TXT)}{curva}{pontos_c}<p class="r8-ax" style="left:540px;top:252px;width:60px">1</p><p class="r8-ax" style="left:780px;top:252px;width:60px">{NE}</p><p class="vz-cap" style="left:548px;top:-6px;width:200px">INÉRCIA</p></div>\n'
      '<div class="lg lg-neu rise" style="--i:2"><p class="lg-k">LEGENDA</p><p class="lg-i"><b>◆ centróide</b>: o tracejado mostra de onde ele veio</p><p class="lg-i"><b>forma e cor</b> = o grupo de cada cliente</p><p class="lg-i"><b>inércia</b> = soma das distâncias² até o centróide, com as duas colunas padronizadas (média 0, desvio 1)</p></div>\n</div>\n'
      f'<div class="vz-chart r8-chart rise" style="--i:2">\n{base_chart}{camadas}\n<p class="vz-cap" style="left:126px;top:22px;width:420px">TICKET MÉDIO (R$)</p>\n'
      f'<p class="vz-cap" style="left:330px;top:744px;width:420px;text-align:right">VISITAS POR MÊS</p>\n{eixos}\n</div>\n</div>\n' + FOOT,
      f"O K-means de verdade, com {len(P2)} clientes da base e só duas colunas, para dar para desenhar: visitas por mês e ticket médio, "
      f"padronizadas. Cada seta é uma etapa; o ponto ciano anda na curva da inércia. Etapa 1: os quatro centróides começam em clientes "
      f"sorteados, e cada cliente vai para o mais perto; a inércia é {br(inr[0], 1)}. "
      + " ".join(f"Etapa {e + 1}: cada centróide anda para a média do seu grupo (o tracejado mostra de onde ele veio), {trocas[e]} clientes trocam de grupo e a inércia cai para {br(inr[e], 1)}." for e in range(1, NE - 1))
      + f" Etapa {NE}: a inércia fica em {br(inr[-1], 1)} e nenhum cliente troca de grupo; com os mesmos grupos, as médias não mudam, "
      f"e os centróides param: o método convergiu. Os quatro grupos que sobram são os mesmos que o K-means acha na base inteira. Cuidado: o "
      f"resultado depende do sorteio inicial. Por isso o scikit-learn roda o K-means várias vezes, com sorteios diferentes (o n_init), "
      f"e fica com a menor inércia.")

# ================================================================== 11. padronizar
ex = R["escala_ex"]
dsd = R["bruto_desvio"]
mu = R["bruto_media"]
mx_b = max(ex["AB_bruto"], ex["AC_bruto"])
mx_p = max(ex["AB_pad"], ex["AC_pad"])


def drow(lbl, v, vmax, ok=False, casas=1):
    return (f'<div class="a9-dr"><p class="a9-dl">{lbl}</p><div class="a9-dt"><div class="a9-db{" a9-db-c" if ok else ""}" style="width:{max(2, 100 * v / vmax):.1f}%"></div></div>'
            f'<p class="a9-dv">{br(v, casas)}</p></div>')


slide("km-escala", "neu",
      '<div class="es-toprow"><h2 class="title rise">Antes de medir,<br><span class="hl">padronize</span></h2><p class="es-lead-r rise" style="--i:1">O K-means mede <b>distância</b>. Sem padronizar, a coluna de números maiores (o ticket, em R$) manda sozinha.</p></div>\n'
      '<div class="a9-cmp">\n<div class="a9-clients">'
      '<div class="a9-cli rise" style="--i:2"><p class="a9-cl">A</p><p class="a9-cv"><b>2</b> visitas · ticket <b>R$ 450</b></p></div>'
      '<div class="a9-cli rise" style="--i:3"><p class="a9-cl">B</p><p class="a9-cv"><b>14</b> visitas · ticket <b>R$ 440</b></p></div>'
      '<div class="a9-cli rise" style="--i:4"><p class="a9-cl a9-cl-c">C</p><p class="a9-cv"><b>2</b> visitas · ticket <b>R$ 300</b></p></div>'
      '<p class="a9-it rise" style="--i:5">Quem é mais parecido com A? B vem <b>7 vezes</b> mais à loja; C vem igual e gasta um pouco menos.</p></div>\n'
      '<div class="a9-pans">\n'
      f'<div class="a9-pan rise" style="--i:4"><p class="vz-k">SEM PADRONIZAR</p>{drow("A–B", ex["AB_bruto"], mx_b)}{drow("A–C", ex["AC_bruto"], mx_b)}'
      '<p class="a9-verdict fx-in fragment" data-fragment-index="1">B parece o mais perto: <b>errado</b>. Os R$ 150 de ticket pesam mais que 12 visitas.</p></div>\n'
      f'<div class="a9-pan rise" style="--i:5"><p class="vz-k">PADRONIZADO</p>{drow("A–B", ex["AB_pad"], mx_p, casas=2)}{drow("A–C", ex["AC_pad"], mx_p, ok=True, casas=2)}'
      '<p class="a9-verdict a9-ok fx-in fragment" data-fragment-index="2">Agora C é o mais perto: <b>certo</b>. Cada coluna pesa pelo quanto varia.</p></div>\n'
      '</div>\n</div>\n'
      f'<div class="lg-row lg-neu rise" style="--i:6"><p class="lg-line"><b>z = (x − μ) / σ</b>: o StandardScaler</p><p class="lg-line"><b>x</b> = o valor; <b>z</b> = o valor padronizado</p><p class="lg-line"><b>μ</b> (média): visitas {br(mu["visitas_mes"], 1)}; ticket R$ {br(mu["ticket_medio"], 0)}</p><p class="lg-line"><b>σ</b> (desvio padrão): visitas {br(dsd["visitas_mes"], 1)}; ticket R$ {br(dsd["ticket_medio"], 0)}</p></div>\n'
      + FOOT,
      f"Por que padronizar antes do K-means. O método mede a distância entre clientes, a distância euclidiana, a de régua. Três clientes: "
      f"A vem 2 vezes por mês e gasta R$ 450 por compra; B vem 14 vezes e gasta R$ 440; C vem 2 vezes e gasta R$ 300. Quem é mais "
      f"parecido com A? Pelo comportamento, C: vem com a mesma frequência e gasta um pouco menos; B vem sete vezes mais à loja. Sem "
      f"padronizar, a distância de A até B é {br(ex['AB_bruto'], 1)} e até C é {br(ex['AC_bruto'], 1)}: os R$ 150 de diferença no "
      f"ticket pesam muito mais que as 12 visitas, só porque o ticket está em reais e tem números maiores. No primeiro clique, o veredito "
      f"errado. Padronizando, cada coluna vira z = (x − μ) / σ: o valor menos a média, dividido pelo desvio padrão. Na base, a média de "
      f"visitas é {br(mu['visitas_mes'], 1)} e o desvio {br(dsd['visitas_mes'], 1)}; o ticket tem média R$ {br(mu['ticket_medio'], 0)} e "
      f"desvio R$ {br(dsd['ticket_medio'], 0)}. Agora A–B vale {br(ex['AB_pad'], 2)} e A–C vale {br(ex['AC_pad'], 2)}: C é o mais "
      f"perto, como deveria. No segundo clique, o veredito certo. É o StandardScaler da aula 04, e ele entra no pipeline do notebook.")

# ================================================================== 12. quantos grupos?
ks, ine, sil, dbi = R["ks"], R["inercia"], R["silhueta"], R["db"]
i4 = ks.index(4)


def kx(j):
    return 70 + 26 + (430 - 52) * j / (len(ks) - 1)


def painel_k(id_, titulo, sub, vals, tipo, melhor, fmt, i):
    vmax = max(vals) * 1.12
    def ky(v): return 360 - 250 * v / vmax
    base = '<path d="M70 100 V360 H500" fill="none" stroke="#121728" stroke-width="3"/>'
    if tipo == "linha":
        base += f'<path d="M{" L".join(f"{kx(j):.1f} {ky(v):.1f}" for j, v in enumerate(vals))}" fill="none" stroke="#2942F2" stroke-width="5"/>'
        base += f'<path d="{"".join(forma("circ", kx(j), ky(v), 7) for j, v in enumerate(vals))}" fill="#2942F2"/>'
        hi = f'<path d="{forma("circ", kx(melhor), ky(vals[melhor]), 16)}" fill="#0BF4E3" stroke="#0D24D9" stroke-width="4"/>'
    else:
        base += "".join(f'<rect x="{kx(j) - 22:.1f}" y="{ky(v):.1f}" width="44" height="{360 - ky(v):.1f}" rx="6" fill="#2942F2"/>' for j, v in enumerate(vals))
        hi = f'<rect x="{kx(melhor) - 22:.1f}" y="{ky(vals[melhor]):.1f}" width="44" height="{360 - ky(vals[melhor]):.1f}" rx="6" fill="#0BF4E3" stroke="#0D24D9" stroke-width="4"/>'
    lx = kx(melhor) - 60
    ly = ky(vals[melhor]) - 52
    return (f'<div class="r8-pane a9-kp rise" style="--i:{i}"><p class="a9-ptitle">{titulo}</p><p class="a9-psub">{sub}</p>'
            + svg(528, 440, f"{titulo}: um valor para cada k de 2 a 8", base)
            + svg(528, 440, f"{titulo}: destaque em k = 4", hi, cls="fx-in fragment", extra=f' data-fragment-index="{i - 1}"')
            + f'<p class="a9-kv fx-in fragment" data-fragment-index="{i - 1}">k = 4: {fmt(vals[melhor])}</p>'
            + '<div class="a9-kx">' + "".join(f"<p>{k}</p>" for k in ks) + "</div></div>")


slide("km-k", "neu",
      '<div class="es-toprow"><h2 class="title rise">Quantos grupos<br><span class="hl">escolher?</span></h2><p class="es-lead-r rise" style="--i:1">O K-means roda com k de 2 a 8 na base inteira. Três medidas, sem resposta certa para comparar, apontam o mesmo <b>k = 4</b>.</p></div>\n'
      '<div class="a9-panes3">'
      + painel_k("ine", "INÉRCIA", "cotovelo: onde para de cair rápido", ine, "linha", i4, lambda v: br(v, 0), 2)
      + painel_k("sil", "SILHUETA", "maior, melhor (de −1 a 1)", sil, "barra", i4, lambda v: br(v, 3), 3)
      + painel_k("db", "DAVIES-BOULDIN", "menor, melhor", dbi, "barra", i4, lambda v: br(v, 3), 4)
      + '</div>\n'
      '<div class="lg-row lg-neu rise" style="--i:5"><p class="lg-line"><b>inércia</b> = soma das distâncias² até o centróide</p><p class="lg-line"><b>cotovelo</b> (<i>elbow</i>) = a dobra da curva da inércia</p><p class="lg-line"><b>silhueta</b> (<i>silhouette</i>) = perto do seu grupo e longe do vizinho?</p><p class="lg-line"><b>Davies-Bouldin</b> = quanto os grupos se confundem</p></div>\n'
      + FOOT,
      f"Quantos grupos? No agrupamento não há resposta para conferir, então se usam medidas da própria forma dos grupos, as da aula 07. O "
      f"K-means rodou na base inteira, com as quatro colunas padronizadas, para k de 2 a 8. Primeiro clique, a inércia: ela sempre cai "
      f"quando k aumenta (com 2.000 grupos, seria zero), então não se escolhe o menor valor, e sim o cotovelo, o ponto onde ela para de cair "
      f"rápido. De k = 3 para 4, cai de {br(ine[1], 0)} para {br(ine[2], 0)}; de 4 para 5, só para {br(ine[3], 0)}: o cotovelo é k = 4. "
      f"Segundo clique, a silhueta: para cada cliente, compara a distância média até o próprio grupo com a distância até o grupo vizinho; "
      f"vai de −1 a 1, e quanto maior, melhor. O pico é k = 4, com {br(sil[i4], 3)}. Terceiro clique, o índice de Davies-Bouldin: mede "
      f"quanto cada grupo se confunde com o mais parecido; quanto menor, melhor. O mínimo também é k = 4, com {br(dbi[i4], 3)}. As três "
      f"medidas concordam: a base tem quatro tipos de cliente. Quando elas discordam, vale a pergunta de negócio: quantos grupos a equipe "
      f"consegue tratar de forma diferente?")

# ================================================================== 12b. as quatro medidas (ELI5)
chs = R["ch"]
MW, MH = 354, 116                       # tamanho do desenho de cada card
AZ, LA, CI, B6, TI, CZ = "#2942F2", "#E8930C", "#0BF4E3", "#0D24D9", "#121728", "#8F97B3"
rngm = np.random.default_rng(9)


def turma(cx, cy, n=8, sx=18, sy=12):
    return [(cx + rngm.normal(0, sx), cy + rngm.normal(0, sy)) for _ in range(n)]


def pontos(pp, cor, r=7, extra=""):
    return f'<path d="{"".join(forma("circ", x, y, r) for x, y in pp)}" fill="{cor}"{extra}/>'


def quiosque(x, y, cor, r=10):
    return f'<path d="{forma("losango", x, y, r)}" fill="{cor}" stroke="{TI}" stroke-width="3"/>'


# 1. inércia: com 2 quiosques todo mundo anda muito; com 4, pouco. A barra de baixo é a caminhada total.
cent4 = [(52, 34), (128, 74), (220, 30), (300, 72)]
turmas4 = [turma(x, y) for x, y in cent4]
cent2 = [(90, 54), (260, 51)]
lin2 = lin4 = ""
for g, pp in enumerate(turmas4):
    for x, y in pp:
        a, b = cent2[0] if g < 2 else cent2[1]
        lin2 += f"M{x:.1f} {y:.1f}L{a} {b}"
        lin4 += f"M{x:.1f} {y:.1f}L{cent4[g][0]} {cent4[g][1]}"
vis_ine = (f'<g opacity="0"><animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;0.4;0.5;0.9;1" dur="7s" repeatCount="indefinite"/>'
           f'<path d="{lin2}" stroke="{AZ}" stroke-width="2" opacity="0.55"/>' + "".join(quiosque(x, y, AZ) for x, y in cent2) + '</g>'
           f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.4;0.5;0.9;1" dur="7s" repeatCount="indefinite"/>'
           f'<path d="{lin4}" stroke="{AZ}" stroke-width="2" opacity="0.55"/>' + "".join(quiosque(x, y, AZ) for x, y in cent4) + '</g>'
           + "".join(pontos(pp, CZ) for pp in turmas4)
           + f'<rect x="0" y="104" width="{MW}" height="10" rx="5" fill="#D5DAEE"/>'
           f'<rect x="0" y="104" width="300" height="10" rx="5" fill="{AZ}"><animate attributeName="width" values="300;300;90;90;300" keyTimes="0;0.4;0.5;0.9;1" dur="7s" repeatCount="indefinite"/></rect>')

# 2. silhueta: um banhista (ciano) anda do meio da turma até a divisa; as duas distâncias mudam.
own, viz = (66, 58), (288, 58)
pa, pb = (96, 40), (176, 62)
vis_sil = (pontos(turma(*own, n=10, sx=24, sy=18), AZ) + pontos(turma(*viz, n=10, sx=24, sy=18), LA)
           + quiosque(*own, AZ) + quiosque(*viz, LA)
           + f'<path d="M{pa[0]} {pa[1]}L{own[0]} {own[1]}" stroke="{B6}" stroke-width="4"><animate attributeName="d" values="M{pa[0]} {pa[1]}L{own[0]} {own[1]};M{pb[0]} {pb[1]}L{own[0]} {own[1]};M{pa[0]} {pa[1]}L{own[0]} {own[1]}" dur="6s" repeatCount="indefinite"/></path>'
           + f'<path d="M{pa[0]} {pa[1]}L{viz[0]} {viz[1]}" stroke="{LA}" stroke-width="4" stroke-dasharray="8 6"><animate attributeName="d" values="M{pa[0]} {pa[1]}L{viz[0]} {viz[1]};M{pb[0]} {pb[1]}L{viz[0]} {viz[1]};M{pa[0]} {pa[1]}L{viz[0]} {viz[1]}" dur="6s" repeatCount="indefinite"/></path>'
           + f'<circle cx="{pa[0]}" cy="{pa[1]}" r="10" fill="{CI}" stroke="{TI}" stroke-width="3"><animate attributeName="cx" values="{pa[0]};{pb[0]};{pa[0]}" dur="6s" repeatCount="indefinite"/><animate attributeName="cy" values="{pa[1]};{pb[1]};{pa[1]}" dur="6s" repeatCount="indefinite"/></circle>')


# 3. Davies-Bouldin: as turmas se espalham até se confundir e depois se juntam de novo.
def espalha(cx, cy, cor, rr):
    pp = [(x - cx, y - cy) for x, y in turma(cx, cy, n=10, sx=17, sy=13)]
    return (f'<g transform="translate({cx} {cy})"><g><animateTransform attributeName="transform" type="scale" values="0.7;1.6;0.7" dur="6s" repeatCount="indefinite"/>'
            f'<circle cx="0" cy="0" r="{rr}" fill="none" stroke="{cor}" stroke-width="2" stroke-dasharray="6 5"/>' + pontos(pp, cor, r=5) + '</g>'
            + quiosque(0, 0, cor) + '</g>')


vis_db = espalha(104, 58, AZ, 44) + espalha(250, 58, LA, 44)


# 4. Calinski-Harabasz: três turmas apertadas se afastam do centro (entre grupos cresce, dentro não muda).
def afasta(cx, cy, dx, dy, cor):
    pp = [(x - cx, y - cy) for x, y in turma(cx, cy, n=8, sx=11, sy=8)]
    v = f"{-dx:.1f} {-dy:.1f};0 0;{-dx:.1f} {-dy:.1f}"
    lin = (f'<path d="M177 58L{cx - dx:.1f} {cy - dy:.1f}" stroke="{TI}" stroke-width="2" stroke-dasharray="5 5" opacity="0.6">'
           f'<animate attributeName="d" values="M177 58L{cx - dx:.1f} {cy - dy:.1f};M177 58L{cx} {cy};M177 58L{cx - dx:.1f} {cy - dy:.1f}" dur="6s" repeatCount="indefinite"/></path>')
    return (lin + f'<g transform="translate({cx} {cy})"><g><animateTransform attributeName="transform" type="translate" values="{v}" dur="6s" repeatCount="indefinite"/>'
            + pontos(pp, cor, r=5) + quiosque(0, 0, cor, r=9) + '</g></g>')


vis_ch = (afasta(52, 26, -70, -18, AZ) + afasta(302, 28, 70, -16, LA) + afasta(178, 100, 0, 30, B6)
          + f'<path d="{forma("x", 177, 58, 7)}" stroke="{TI}" stroke-width="3"/>')

MEDIDAS = [
    ("INÉRCIA", "a caminhada total", vis_ine, "Dois quiosques, todo mundo anda muito; com quatro, a barra da caminhada encolhe",
     "Some quanto cada banhista anda até o seu quiosque, <b>ao quadrado</b>.",
     "Sempre cai. Procure o <b>cotovelo</b>, não o menor valor.", f"k = 4: {br(ine[i4], 0)}"),
    ("SILHUETA", "meu quiosque ou o vizinho?", vis_sil, "Um banhista ciano anda até a divisa: a linha para o seu quiosque cresce e a do vizinho encolhe",
     "Cada banhista compara a distância até o <b>seu quiosque</b> e até o <b>vizinho</b>.",
     "De −1 a 1: 1, lugar certo; 0, na divisa; negativo, errado.", f"k = 4: {br(sil[i4], 3)}"),
    ("DAVIES-BOULDIN", "as turmas se confundem?", vis_db, "Duas turmas se espalham até os círculos se tocarem e depois se juntam de novo",
     "Para cada turma: quanto ela <b>se espalha</b>, dividido pela distância até a <b>vizinha</b>.",
     "A partir de 0. <b>Menor</b> é melhor: juntas e longe.", f"k = 4: {br(dbi[i4], 3)}"),
    ("CALINSKI-HARABASZ", "longe entre si, junto dentro", vis_ch, "Três turmas apertadas se afastam do centro e voltam",
     "Quanto os quiosques ficam <b>longe entre si</b>, dividido por quanto cada turma <b>se espalha</b>.",
     "<b>Maior</b> é melhor, sem teto. Aqui salta em k = 4.", f"k = 4: {br(chs[i4], 0)}"),
]
m_cards = ""
for m_j, (m_nome, m_tag, m_vis, m_lab, m_txt, m_esp, m_val) in enumerate(MEDIDAS):
    m_cards += (f'<div class="a9-mc rise" style="--i:{2 + m_j}"><p class="a9-mn">{m_nome}</p><p class="a9-mtag">{m_tag}</p>'
                f'<div class="a9-mv">{svg(MW, MH, m_lab, m_vis)}</div><p class="a9-mt">{m_txt}</p>'
                f'<div {frag("fx-in a9-me", m_j + 1)}><p class="a9-mel">O QUE ESPERAR</p><p class="a9-met">{m_esp}</p><p class="a9-mev">{m_val}</p></div></div>')
slide("km-metricas", "neu",
      '<div class="es-toprow"><h2 class="title rise">As medidas<br><span class="hl">sem mistério</span></h2><p class="es-lead-r rise" style="--i:1">De volta à Praia do Futuro: o banhista é o cliente e o quiosque é o centróide. Cada medida faz uma pergunta diferente sobre os grupos.</p></div>\n'
      f'<div class="a9-m4">{m_cards}</div>\n'
      '<div class="lg-row lg-neu rise" style="--i:6"><p class="lg-line"><b>banhista</b> (●) = cliente · <b>quiosque</b> (◆) = centróide</p><p class="lg-line"><b>turma</b> = os banhistas de um quiosque: um grupo</p>'
      '<p class="lg-line"><b>k</b> = número de grupos (de quiosques)</p><p class="lg-line"><b>ao quadrado</b> = quem está longe pesa muito mais</p></div>\n'
      + FOOT,
      f"As quatro medidas em linguagem de criança, de volta à Praia do Futuro: o banhista é o cliente, o quiosque é o centróide e a turma de "
      f"cada quiosque é um grupo. Os desenhos se mexem sozinhos; cada clique revela o que esperar de uma medida. Inércia: some quanto cada "
      f"banhista anda até o seu quiosque, com a distância ao quadrado, para quem está longe pesar mais. Com mais quiosques, todo mundo anda "
      f"menos, e a barra encolhe: a inércia sempre cai quando k cresce. Por isso não se escolhe o menor valor, e sim o cotovelo, onde abrir "
      f"mais um quiosque quase não ajuda. Na base, k = 4 tem {br(ine[i4], 0)}. Silhueta: cada banhista compara a distância média até a "
      f"própria turma, chamada a, com a distância média até a turma vizinha, chamada b, e calcula b menos a, dividido pelo maior dos dois. "
      f"Perto de 1, ele está no lugar certo; perto de 0, está na divisa; negativo, estaria melhor no vizinho. A silhueta do agrupamento é a "
      f"média de todos: {br(sil[i4], 3)} em k = 4. Davies-Bouldin: para cada turma, o quanto ela se espalha, somado ao espalhamento da "
      f"vizinha mais parecida, dividido pela distância entre os quiosques; depois, a média. Começa em 0 e quanto menor, melhor: turmas "
      f"apertadas e longe. Em k = 4, {br(dbi[i4], 3)}. Calinski-Harabasz: a dispersão entre os quiosques dividida pela dispersão dentro "
      f"das turmas, corrigida pelo número de grupos e de clientes. Quanto maior, melhor, e não tem teto, então só se compara dentro da "
      f"mesma base. Aqui ela salta de {br(chs[ks.index(3)], 0)} em k = 3 para {br(chs[i4], 0)} em k = 4 e depois fica no mesmo patamar "
      f"({br(chs[ks.index(5)], 0)} em k = 5): o salto aponta k = 4, mas sem pico claro. Por isso se olha mais de uma medida.")

# ================================================================== 13. divisória 03
rng = np.random.default_rng(2)
c16 = np.array([[-1.5, 0.2], [1.4, 0.6], [0.3, -1.4], [0.0, 1.6]])
p16 = np.vstack([c16[i % 4] + rng.normal(0, 0.35, 2) for i in range(16)])
L16 = linkage(p16, "ward")
ordem = dendrogram(L16, no_plot=True)["leaves"]
fx16 = [0.0] * 16
for pos, folha in enumerate(ordem):
    fx16[folha] = round(pos * 5.2 / 15, 3)
lab16 = fcluster(L16, 4, "maxclust") - 1
divisor("sec-outros", "03", "Outros algoritmos", "Juntar os parecidos passo a passo, ou seguir a densidade",
        cenas.dendro([[int(a), int(b), round(float(h), 3)] for a, b, h, _ in L16], fx16, [int(x) for x in lab16]),
        "Início dos outros algoritmos. A animação é um dendrograma em 3D: 16 clientes na base. A cada passo, os dois grupos mais "
        "parecidos se juntam, e a altura da junção é a distância entre eles. Com a árvore pronta, o plano ciano corta a árvore numa "
        "altura e sobram quatro grupos. É o agrupamento hierárquico, o primeiro dos dois algoritmos desta parte; o outro é o DBSCAN.", still=12)

# ================================================================== 14. hierárquico
hi = R["hier"]
HP = np.array(hi["pontos"])
LK = np.array(hi["linkage"])
nh = len(HP)
hord = dendrogram(LK, no_plot=True)["leaves"]
hgr = [GRUPO_NOME[g] for g in hi["grupos"]]
x0, x1 = HP[:, 0].min(), HP[:, 0].max()
y0, y1 = HP[:, 1].min(), HP[:, 1].max()


def hx(v):
    return 130 + 560 * (v - x0) / (x1 - x0)


def hy(v):
    return 300 - 240 * (v - y0) / (y1 - y0)


HXY = [(hx(a), hy(b)) for a, b in HP]
# posições do dendrograma
leaf_x = {f: 120 + 560 * i / (nh - 1) for i, f in enumerate(hord)}
NX, NYv = dict(leaf_x), {i: 0.0 for i in range(nh)}
HMAX = LK[-1, 2]


def dy(h):
    return 760 - 290 * h / HMAX


segs = []
for m, (a, b, h, _) in enumerate(LK):
    a, b = int(a), int(b)
    xa, xb = NX[a], NX[b]
    segs.append(f"M{xa:.1f} {dy(NYv[a]):.1f}V{dy(h):.1f}H{xb:.1f}V{dy(NYv[b]):.1f}")
    NX[nh + m] = (xa + xb) / 2
    NYv[nh + m] = h
membros = {i: [i] for i in range(nh)}
for m, (a, b, h, _) in enumerate(LK):
    membros[nh + m] = membros[int(a)] + membros[int(b)]


def cascos(nmerge):
    """Contorno de cada grupo com 2+ clientes depois de `nmerge` junções."""
    vivos = set(range(nh))
    for m in range(nmerge):
        a, b = int(LK[m, 0]), int(LK[m, 1])
        vivos -= {a, b}
        vivos.add(nh + m)
    out = ""
    for v in vivos:
        mb = membros[v]
        if len(mb) < 2:
            continue
        xs = [HXY[i][0] for i in mb]
        ys = [HXY[i][1] for i in mb]
        cxm, cym = np.mean(xs), np.mean(ys)
        rx = min(max(30, (max(xs) - min(xs)) / 2 + 28), min(cxm - 112, 718 - cxm))
        ry = min(max(30, (max(ys) - min(ys)) / 2 + 28), min(cym - 42, 318 - cym))
        out += f'<ellipse cx="{cxm:.1f}" cy="{cym:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#0BF4E3" fill-opacity="0.18" stroke="#0D24D9" stroke-width="3" stroke-dasharray="8 6"/>'
    return out


ETH = [(0, "10 grupos", "Cada cliente começa sozinho"),
       (3, "7 grupos", f"Junta os mais parecidos: altura {br(LK[0, 2], 2)} a {br(LK[2, 2], 2)}"),
       (6, "4 grupos", "O corte tracejado deixa 4 grupos"),
       (8, "2 grupos", "Grupos inteiros se juntam, mais alto"),
       (9, "1 grupo", "Árvore completa: o corte escolhe o k")]
hbase = ('<path d="M110 40 V320 H720" fill="none" stroke="#121728" stroke-width="3"/><path d="M110 440 V760 H720" fill="none" stroke="#121728" stroke-width="3"/>'
         + "".join(grupo_path(hgr[i], [HXY[i]], r=10) for i in range(nh))
         + "".join(grupo_path(hgr[f], [(leaf_x[f], 782)], r=9) for f in range(nh)))
hlay = ""
prev = 0
for e, (nm, _, _) in enumerate(ETH):
    if e == 0:
        continue
    d = "".join(segs[prev:nm])
    hlay += svg(760, 792, f"Etapa {e + 1}: as junções do dendrograma", f'<path d="{d}" fill="none" stroke="#2942F2" stroke-width="4"/>', cls="fx-in fragment", extra=f' data-fragment-index="{e}"')
    prev = nm
hlay += svg(760, 792, "Etapa 2: contorno dos grupos depois de 3 junções", cascos(3), cls="fx-now fragment", extra=' data-fragment-index="1"')
hlay += svg(760, 792, "Os 4 grupos do corte", cascos(6), cls="fx-in fragment", extra=' data-fragment-index="2"')
corte = dy((LK[5, 2] + LK[6, 2]) / 2)
hcut = f'<path d="M110 {corte:.1f} H720" stroke="#0BF4E3" stroke-width="5" stroke-dasharray="14 8"/><path d="M110 {corte:.1f} H720" stroke="#0D24D9" stroke-width="2" stroke-dasharray="14 8"/>'
hlay += svg(760, 792, "A linha de corte que deixa 4 grupos", hcut, cls="fx-now fragment", extra=' data-fragment-index="2"')
hlay += svg(760, 792, "A linha de corte, de novo, com a árvore completa", hcut, cls="fx-in fragment", extra=f' data-fragment-index="{len(ETH) - 1}"')
HTX = []
for e, (nm, big, s) in enumerate(ETH):
    kind = "fx-out" if e == 0 else ("fx-in" if e == len(ETH) - 1 else "fx-now")
    HTX.append(f'<div class="r8-etx r8-etx-w {kind} fragment" data-fragment-index="{max(1, e)}"><p class="r8-k">ETAPA {e + 1} DE {len(ETH)}</p><p class="r8-big">{big}</p><p class="r8-v">{s}</p></div>')
conc = R["concordancia_km_ag"]
slide("mod-hierarquico", "",
      '<div class="vz-split">\n<div class="vz-info"><h2 class="title rise">Agrupamento<br><span class="hl">hierárquico</span></h2>\n'
      f'<div class="r8-gd r8-gd-s rise" style="--i:1">{"".join(HTX)}</div>\n'
      '<p class="a9-it rise" style="--i:2">Começa com cada cliente sozinho e, a cada passo, <b>junta os dois grupos mais parecidos</b>. Não precisa de k para rodar: o k sai do <b>corte</b> da árvore.</p>\n'
      f'<div class="lg lg-neu rise" style="--i:3"><p class="lg-k">LEGENDA</p><p class="lg-i"><b>dendrograma</b> = a árvore das junções; a altura é a distância</p><p class="lg-i"><b>Ward</b> = junta o par que menos aumenta a inércia</p><p class="lg-i">Na base inteira, o hierárquico concorda com o K-means em <b>{br(conc * 100, 1)}%</b> dos clientes</p></div>\n</div>\n'
      f'<div class="vz-chart r8-chart rise" style="--i:2">\n{svg(760, 792, "Dez clientes: em cima, visitas por mês contra ticket médio, padronizados; embaixo, o dendrograma", hbase)}{hlay}\n'
      '<p class="vz-cap" style="left:126px;top:4px;width:420px">TICKET MÉDIO</p>\n<p class="vz-cap" style="left:300px;top:334px;width:420px;text-align:right">VISITAS POR MÊS</p>\n'
      '<p class="vz-cap" style="left:126px;top:396px;width:520px">ALTURA DA JUNÇÃO (DISTÂNCIA)</p>\n</div>\n</div>\n' + FOOT,
      f"O agrupamento hierárquico, no tipo mais usado, o aglomerativo, com dez clientes da base para dar para ver. Em cima, os clientes "
      f"no plano de visitas e ticket, padronizados; embaixo, o dendrograma, a árvore das junções, com cada cliente numa folha. Etapa 1: "
      f"cada cliente é um grupo sozinho, são dez grupos. Etapa 2: o método junta os dois clientes mais parecidos e repete; as três "
      f"primeiras junções acontecem bem embaixo, com altura de {br(LK[0, 2], 2)} a {br(LK[2, 2], 2)}, porque são clientes quase iguais. "
      f"Etapa 3: depois de seis junções sobram quatro grupos; a linha tracejada é o corte que deixa exatamente quatro. Etapa 4: agora "
      f"grupos inteiros se juntam, e as junções sobem: são grupos diferentes. Etapa 5: a última junção, na altura {br(LK[-1, 2], 2)}, "
      f"deixa todo mundo num grupo só. A árvore pronta mostra todas as escolhas de k de uma vez: é só escolher a altura do corte. A "
      f"ligação de Ward junta, a cada passo, o par que menos aumenta a inércia, o mesmo critério do K-means; por isso, na base inteira, "
      f"os dois concordam em {br(conc * 100, 1)}% dos clientes. O preço: o hierárquico compara todos os pares, e fica lento em bases "
      f"grandes.")

# ================================================================== 15. DBSCAN
lu = R["luas"]
LP = np.array(lu["pontos"])


def lx_(v):
    return 50 + 708 * (v + 1.25) / 3.5


def ly_(v):
    return 350 - 250 * (v + 0.85) / 2.2


LXY = [(lx_(a), ly_(b)) for a, b in LP]
cinza = f'<path d="{"".join(forma("circ", x, y, 6) for x, y in LXY)}" fill="#8F97B3" fill-opacity="0.75"/>'
gA, gB = "compra do mês", "caçador de ofertas"


def colorir(rot):
    o = grupo_path(gA, [LXY[i] for i in range(len(LXY)) if rot[i] == 0], r=7) + grupo_path(gB, [LXY[i] for i in range(len(LXY)) if rot[i] == 1], r=7)
    nz = [LXY[i] for i in range(len(LXY)) if rot[i] == -1]
    if nz:
        o += f'<path d="{"".join(forma("x", x, y, 9) for x, y in nz)}" stroke="#121728" stroke-width="4" stroke-linecap="round"/>'
    return o


eps_px = 0.2 * 250 / 2.2
nucleos = (f'<path d="{"".join(forma("circ", LXY[i][0], LXY[i][1], 6) for i in range(len(LXY)) if lu["core"][i])}" fill="#2942F2" fill-opacity="0.85"/>'
           f'<circle cx="{LXY[5][0]:.1f}" cy="{LXY[5][1]:.1f}" r="{eps_px:.1f}" fill="#0BF4E3" fill-opacity="0.25" stroke="#0D24D9" stroke-width="3"/>')
kmc = sum(1 for i in range(180) if lu["km"][i] != lu["km"][0 if i < 90 else 90])
slide("mod-dbscan", "neu",
      '<div class="es-toprow"><h2 class="title rise">DBSCAN:<br><span class="hl">seguir a densidade</span></h2><p class="es-lead-r rise" style="--i:1">Pedidos de entrega no mapa, ao longo de <b>duas avenidas curvas</b>, e alguns pedidos soltos. Quem acerta os grupos?</p></div>\n'
      '<div class="a9-moons">\n'
      f'<div class="r8-pane a9-mp rise" style="--i:2"><p class="a9-ptitle">K-MEANS · k = 2</p>{svg(808, 430, "Os pedidos de entrega, em cinza", cinza)}'
      f'{svg(808, 430, "O K-means corta as duas avenidas com uma linha reta", colorir(lu["km"]), cls="fx-in fragment", extra=chr(32) + "data-fragment-index=" + chr(34) + "1" + chr(34))}'
      '<p class="a9-psub fx-in fragment" data-fragment-index="1" style="top:378px">Corta reto: grupos redondos, cada um em volta de um centro</p></div>\n'
      f'<div class="r8-pane a9-mp rise" style="--i:3"><p class="a9-ptitle">DBSCAN · ε = {br(lu["eps"], 1)} · mínimo {lu["min_samples"]}</p>{svg(808, 430, "Os mesmos pedidos, em cinza", cinza)}'
      f'{svg(808, 430, "Os pontos núcleo, com vizinhos suficientes no raio ε", nucleos, cls="fx-now fragment", extra=chr(32) + "data-fragment-index=" + chr(34) + "2" + chr(34))}'
      f'{svg(808, 430, "O DBSCAN segue cada avenida e marca os pedidos soltos como ruído", colorir(lu["db"]), cls="fx-in fragment", extra=chr(32) + "data-fragment-index=" + chr(34) + "3" + chr(34))}'
      '<p class="a9-psub fx-now fragment" data-fragment-index="2" style="top:378px">Núcleo: tem ao menos 5 vizinhos dentro do raio ε</p>'
      f'<p class="a9-psub fx-in fragment" data-fragment-index="3" style="top:378px">Segue as avenidas: {lu["db_grupos"]} grupos e {lu["db_ruido"]} pedidos de ruído (✕)</p></div>\n'
      '</div>\n'
      '<div class="lg-row lg-neu rise" style="--i:4"><p class="lg-line" style="grid-column:1 / -1"><b>DBSCAN</b> = <i>Density-Based Spatial Clustering of Applications with Noise</i>: agrupamento por densidade, com ruído</p><p class="lg-line"><b>ε</b> (épsilon) = o raio da vizinhança; <b>mínimo</b> = min_samples</p><p class="lg-line"><b>✕ ruído</b> = longe de qualquer grupo (rótulo −1)</p></div>\n'
      + FOOT,
      f"O DBSCAN, sigla de Density-Based Spatial Clustering of Applications with Noise, ou agrupamento espacial por densidade com ruído. "
      f"O exemplo é inventado para mostrar a diferença: 180 pedidos de entrega ao longo de duas avenidas curvas e 10 pedidos soltos. No "
      f"primeiro clique, o K-means com k = 2: ele procura dois centros e corta o mapa com uma linha reta, misturando as duas avenidas, "
      f"porque só sabe fazer grupos redondos. No segundo, o DBSCAN olha a vizinhança de cada ponto: o círculo ciano é o raio ε (épsilon), "
      f"aqui {br(lu['eps'], 1)}. Quem tem pelo menos {lu['min_samples']} vizinhos dentro do raio é um ponto núcleo, em azul. No terceiro, "
      f"os núcleos vizinhos se encadeiam e formam os grupos, seguindo a curva de cada avenida: {lu['db_grupos']} grupos. Quem não está perto "
      f"de nenhum núcleo vira ruído, o ✕, com o rótulo −1: {lu['db_ruido']} pedidos. Vantagens: não precisa dizer o k, acha formas "
      f"quaisquer e separa o ruído, o que é útil para achar anomalias, como acessos estranhos numa rede. Desvantagem: escolher o ε e o "
      f"mínimo exige teste, e grupos com densidades diferentes atrapalham. Na base da aula, que tem nuvens redondas, ele vai sair pior "
      f"que o K-means, como mostra a comparação da parte prática.")

# ================================================================== 16. comparar
CMP = [("K-means", "sim", "redondos, em volta de um centro", "não", "sim: predict"),
       ("Hierárquico", "não: corte", "depende da ligação (Ward: redondos)", "não", "não"),
       ("DBSCAN", "não: ε e mínimo", "qualquer forma, pela densidade", "sim (−1)", "não")]


def tag(v):
    return f'<p class="{"a9-yes" if v.startswith("sim") else "a9-no"}">{v}</p>'


linhas = "".join(f'<div class="a9-qrow fx-in fragment" data-fragment-index="{i + 1}"><p class="r8-tm">{m}</p>{tag(a)}<p class="a9-qt">{b}</p>{tag(c)}{tag(d)}</div>' for i, (m, a, b, c, d) in enumerate(CMP))
slide("mod-comparar", "neu",
      '<div class="es-toprow"><h2 class="title rise">Qual usar<br><span class="hl">e quando?</span></h2><p class="es-lead-r rise" style="--i:1">Os três agrupam sem resposta certa. O que muda é o que você precisa dizer antes e o que recebe depois.</p></div>\n'
      '<div class="r8-card a9-tcard rise" style="--i:2"><div class="a9-qrow r8-thead"><p class="r8-th">ALGORITMO</p><p class="r8-th">PRECISA DE k?</p><p class="r8-th">FORMA DOS GRUPOS</p><p class="r8-th">ACHA RUÍDO?</p><p class="r8-th">CLIENTE NOVO?</p></div>'
      + linhas + '</div>\n'
      '<p class="r8-insight fx-in fragment" data-fragment-index="4"><b>Na prática:</b> comece pelo K-means; confirme com o hierárquico; use o DBSCAN quando houver forma curva ou ruído.</p>\n'
      '<div class="lg-row lg-neu rise" style="--i:3"><p class="lg-line"><b>predict</b> = dá o grupo de um cliente novo sem refazer tudo</p><p class="lg-line"><b>ruído</b> = pontos que não pertencem a grupo nenhum</p><p class="lg-line"><b>ligação</b> (<i>linkage</i>) = como medir a distância entre grupos</p><p class="lg-line"><b>Base grande:</b> o hierárquico fica lento (compara todos os pares)</p></div>\n'
      + FOOT,
      "Os três algoritmos lado a lado; cada clique revela uma linha. K-means: precisa do k antes, faz grupos redondos em volta de um centro, "
      "põe todo cliente em algum grupo (não acha ruído) e tem predict: um cliente novo vai para o centróide mais perto, sem refazer nada. "
      "Hierárquico: não precisa do k para rodar, porque o k sai do corte da árvore; a forma depende da ligação, e a de Ward, a mais usada, "
      "também faz grupos redondos; não acha ruído, não tem predict e fica lento em bases grandes, porque compara todos os pares de clientes. "
      "DBSCAN: não pede k, mas pede o raio ε e o mínimo de vizinhos; acha grupos de qualquer forma e separa o ruído com o rótulo −1; também "
      "não tem predict. Último clique, a regra prática: comece pelo K-means, confirme com o hierárquico e use o DBSCAN quando houver forma "
      "curva ou ruído, como na detecção de anomalias.")

# ================================================================== 17. divisória 04
divisor("sec-pratica", "04", "Agrupamento na prática", "Do arquivo aos grupos com nome, e um cliente novo", cenas.silhueta3d(sil),
        f"Início da parte prática. As colunas em 3D são a silhueta do K-means na base da aula, para k de 2 a 8. A coluna ciano, a mais "
        f"alta, é k = 4, com {br(sil[i4], 3)}. Agora o caminho completo do notebook: preparar, escolher k, comparar os algoritmos, "
        f"descrever os grupos e classificar um cliente novo.", still=3)

# ================================================================== 18. fluxo
FL = [("Obtenção", "O que tem na base?", ["pd.read_csv", "mapa de tipos", "isna().sum()", "outliers pelo IQR"]),
      ("Preparação", "Como medir distância?", ["SimpleImputer", "Capping", "StandardScaler", "ColumnTransformer"]),
      ("Quantos grupos?", "Qual k separa melhor?", ["KMeans: k de 2 a 8", "inertia_", "silhouette_score", "davies_bouldin_score"]),
      ("Comparação e perfis", "Quem são os grupos?", ["AgglomerativeClustering", "DBSCAN", "groupby().mean()", "PCA"]),
      ("Uso", "E um cliente novo?", ["joblib.dump", "joblib.load", "predict"])]
slide("pr-fluxo", "neu",
      '<div class="es-toprow"><h2 class="title rise">O caminho<br><span class="hl">do notebook</span></h2><p class="es-lead-r rise" style="--i:1">Cada etapa responde uma pergunta. O <b>Pipeline</b> junta o pré-processamento e o K-means numa peça só.</p></div>\n'
      '<div class="r8-steps">' + "".join(
          f'<div class="rise" style="--i:{i + 2}"><div class="r8-step fx-hi fragment" data-fragment-index="{i + 1}"><div class="c2-badge r8-badge"><p>{i + 1}</p></div><div class="r8-sh"><h3 class="r8-st">{t}</h3><p class="r8-sq">{q}</p></div><div class="r8-chips">'
          + "".join(f'<p class="r8-code">{c}</p>' for c in cs) + "</div></div></div>" for i, (t, q, cs) in enumerate(FL)) + '</div>\n' + FOOT,
      "O caminho do notebook. Cada clique destaca uma etapa. 1, obtenção: ler o arquivo, montar o mapa de tipos, contar as lacunas e achar "
      "os outliers pelo IQR (intervalo interquartil). 2, preparação: o K-means mede distância, então as quatro colunas de comportamento "
      "precisam estar completas e na mesma escala: SimpleImputer para as lacunas, Capping para os extremos e StandardScaler para a escala, "
      "juntos num ColumnTransformer. 3, quantos grupos: o K-means roda com k de 2 a 8, e a inércia, a silhueta e o Davies-Bouldin apontam "
      "o melhor k. 4, comparação e perfis: o hierárquico e o DBSCAN rodam na mesma base; depois, a média de cada coluna por grupo dá a cara "
      "de cada grupo, e a PCA desenha os quatro grupos num mapa de duas dimensões. 5, uso: salvar o Pipeline com joblib e, para um cliente "
      "novo, o predict diz o grupo.")

# ================================================================== 19. preparação
cap = R["capping_ticket"]
slide("pr-preparo", "neu",
      '<div class="es-toprow"><h2 class="title rise">Preparar para<br><span class="hl">medir distância</span></h2><p class="es-lead-r rise" style="--i:1">Só as 4 colunas de comportamento entram. O Pipeline aprende as medianas, os limites e as escalas e aplica tudo de uma vez.</p></div>\n'
      '<div class="r8-pwrap"><div class="r8-lanes">'
      '<div class="rise" style="--i:2"><div class="r8-lane fx-hi fragment" data-fragment-index="1"><div class="r8-lh"><p class="lp-tag">COMPORTAMENTO</p><p class="r8-lc">visitas_mes · ticket_medio · dias_ultima_compra · pct_promocao</p></div><div class="r8-lchips"><p class="r8-code">1 · mediana</p><p class="r8-code">2 · capping 1% e 99%</p><p class="r8-code">3 · StandardScaler</p></div></div></div>'
      '<div class="rise" style="--i:3"><div class="r8-lane fx-hi fragment" data-fragment-index="2"><div class="r8-lh"><p class="lp-tag">PERFIL</p><p class="r8-lc">idade · renda · família · distância · cidade · canal</p></div><div class="r8-lchips"><p class="r8-code">fica de fora</p><p class="r8-code">descreve os grupos depois</p></div></div></div>'
      '<div class="rise" style="--i:4"><div class="r8-lane fx-hi fragment" data-fragment-index="3"><div class="r8-lh"><p class="lp-tag">IDENTIFICADOR</p><p class="r8-lc">cliente_id</p></div><div class="r8-lchips"><p class="r8-code">fica de fora</p></div></div></div>'
      '</div><div class="r8-nums">'
      f'<div class="r8-num fx-in fragment" data-fragment-index="1"><p class="r8-nb">{R["com_lacuna_comp"]}</p><p class="r8-nt">clientes com lacuna no comportamento: preenchidos, nenhum apagado</p></div>'
      f'<div class="r8-num fx-in fragment" data-fragment-index="2"><p class="r8-nb">R$ {br(R["ticket_top"][0], 0)} → {br(cap[1], 0)}</p><p class="r8-nt">o capping corta o ticket digitado sem a vírgula</p></div>'
      '<div class="r8-num fx-in fragment" data-fragment-index="3"><p class="r8-nb">média 0 · desvio 1</p><p class="r8-nt">as 4 colunas na mesma escala</p></div>'
      '</div></div>\n'
      '<div class="lg-row lg-neu rise" style="--i:5"><p class="lg-line"><b>capping</b> (winsorização) = limita os extremos aos percentis</p><p class="lg-line"><b>StandardScaler</b> = média 0 e desvio 1 em cada coluna</p><p class="lg-line"><b>mediana</b> = o valor do meio: não se assusta com outlier</p><p class="lg-line">sem <b>y</b>: não há treino e teste para separar</p></div>\n'
      + FOOT,
      f"A preparação. Os cliques destacam uma faixa por vez e mostram o número que ela resolve. Comportamento: as quatro colunas que entram "
      f"no agrupamento. As lacunas viram a mediana da coluna, e nenhum cliente é apagado: são {R['com_lacuna_comp']} clientes com alguma "
      f"lacuna no comportamento. O capping, ou winsorização, limita os extremos aos percentis 1% e 99%: o ticket de R$ "
      f"{br(R['ticket_top'][0], 2)}, digitado sem a vírgula, vira R$ {br(cap[1], 2)}. Isso importa muito no K-means: um único outlier "
      f"pode puxar um centróide para longe ou ganhar um grupo só para ele. Depois, o StandardScaler deixa as quatro colunas com média 0 e "
      f"desvio 1, como no slide da padronização. Perfil e identificador ficam de fora: o perfil descreve os grupos depois. Uma diferença "
      f"para a aula 08: como não existe y, não há o que esconder num teste; o modelo usa a base inteira, e quem avalia são as medidas de "
      f"forma dos grupos.")

# ================================================================== 20. resultados
alg = R["algoritmos"]
ORD = [("K-means · k = 4", alg["K-means"]), ("Hierárquico · Ward", alg["Hierárquico (Ward)"]), ("DBSCAN · ε = 0,5", alg["DBSCAN"])]
best_s = max(a["silhueta"] for _, a in ORD)
best_d = min(a["db"] for _, a in ORD)


def cel(v, best, casas=3):
    return f'<div class="r8-tcell"><p class="r8-tv{" r8-tbest" if abs(v - best) < 1e-9 else ""}">{br(v, casas)}</p></div>'


rows = ""
for i, (nome, a) in enumerate(ORD):
    rows += (f'<div class="a9-trow fx-in fragment" data-fragment-index="{3 - i}"><p class="r8-tm">{nome}</p><div class="r8-tcell"><p class="r8-tv">{a["grupos"]}</p></div>'
             + cel(a["silhueta"], best_s) + cel(a["db"], best_d)
             + f'<div class="r8-tcell"><p class="r8-tv">{a["ruido"]}</p></div><div class="r8-tcell"><p class="r8-ts">{" · ".join(br(t, 0) for t in a["tamanhos"])}</p></div></div>')
slide("pr-resultados", "neu",
      '<div class="es-toprow"><h2 class="title rise">Os três algoritmos<br><span class="hl">na base da aula</span></h2><p class="es-lead-r rise" style="--i:1">As mesmas 4 colunas padronizadas, os 2.000 clientes. Em ciano, o melhor de cada medida.</p></div>\n'
      '<div class="r8-card a9-tcard rise" style="--i:2"><div class="a9-trow r8-thead"><p class="r8-th">ALGORITMO</p><p class="r8-th">GRUPOS</p><p class="r8-th">SILHUETA</p><p class="r8-th">DAVIES-BOULDIN</p><p class="r8-th">RUÍDO</p><p class="r8-th">CLIENTES POR GRUPO</p></div>'
      + rows + '</div>\n'
      f'<p class="r8-insight fx-in fragment" data-fragment-index="3"><b>K-means e hierárquico concordam em {br(conc * 100, 1)}% dos clientes:</b> os 4 grupos são reais, não sorte do sorteio.</p>\n'
      '<div class="lg-row lg-neu rise" style="--i:3"><p class="lg-line"><b>silhueta</b> = de −1 a 1 (maior, melhor)</p><p class="lg-line"><b>Davies-Bouldin</b> = a partir de 0 (menor, melhor)</p><p class="lg-line"><b>ruído</b> = clientes sem grupo (só o DBSCAN marca)</p><p class="lg-line"><b>ε</b> = 0,5 e mínimo de 10 vizinhos no DBSCAN</p></div>\n'
      + FOOT,
      f"A comparação do notebook, com os 2.000 clientes e as quatro colunas padronizadas. Os cliques revelam de baixo para cima. Em "
      f"terceiro, o DBSCAN, com raio de 0,5 e mínimo de 10 vizinhos: achou só {alg['DBSCAN']['grupos']} grupos e marcou "
      f"{alg['DBSCAN']['ruido']} clientes como ruído; a silhueta cai para {br(alg['DBSCAN']['silhueta'], 3)}. As nuvens desta base são "
      f"redondas e encostadas, e a densidade não separa umas das outras: é o caso em que ele perde. Em segundo, o hierárquico com Ward e "
      f"corte em 4 grupos: silhueta de {br(alg['Hierárquico (Ward)']['silhueta'], 3)} e Davies-Bouldin de "
      f"{br(alg['Hierárquico (Ward)']['db'], 3)}. Em primeiro, por pouco, o K-means com k = 4: silhueta de "
      f"{br(alg['K-means']['silhueta'], 3)} e Davies-Bouldin de {br(alg['K-means']['db'], 3)}. O mais importante está na última linha: o "
      f"K-means e o hierárquico, dois métodos com lógicas diferentes, colocam {br(conc * 100, 1)}% dos clientes no mesmo grupo. Isso dá "
      f"confiança de que os quatro grupos existem nos dados. Os tamanhos ficam entre 393 e 597 clientes: nenhum grupo é minúsculo.")

# ================================================================== 20b. os 12 algoritmos (notebook, seção 7)
DOZE = [  # nome, ideia, marca ruído?
    ("K-means", "O centro é a média. Rápido; grupos redondos.", False),
    ("K-medoids", "O centro é um cliente real. Aguenta outlier.", False),
    ("Fuzzy C-Means", "Cada cliente pertence um pouco a cada grupo.", False),
    ("Mistura gaussiana", "Cada grupo é um sino; dá a probabilidade.", False),
    ("SOM", "Rede neural em grade; vizinhos aprendem juntos.", False),
    ("BIRCH", "Resume a base numa árvore: para bases enormes.", False),
    ("Hierárquico", "Junta os parecidos e desenha o dendrograma.", False),
    ("Espectral", "Corta o grafo de parecidos nas ligações fracas.", False),
    ("Mean Shift", "Sobe ao pico de densidade; acha quantos grupos.", False),
    ("DBSCAN", "Um só raio para a base inteira.", True),
    ("HDBSCAN", "Testa todas as densidades; dispensa o raio.", True),
    ("OPTICS", "Aceita densidades variadas; o mais lento.", True),
]
d_tiles = ""
for d_i, (d_nome, d_ideia, d_ruido) in enumerate(DOZE):
    d_pill = '<p class="a9-dzp">marca ruído</p>' if d_ruido else ('<p class="a9-dzp">o escolhido</p>' if d_nome == "K-means" else "")
    d_tiles += (f'<div class="a9-dz{" a9-dz-hi" if d_nome == "K-means" else ""} rise" style="--i:{2 + d_i // 4}">{d_pill}<p class="a9-dzn">{d_nome}</p>'
              f'<p class="a9-dzt">{d_ideia}</p></div>')
slide("pr-doze", "neu",
      '<div class="es-toprow"><h2 class="title rise">12 algoritmos,<br><span class="hl">12 ideias de grupo</span></h2><p class="es-lead-r rise" style="--i:1">Cada um parte de uma ideia diferente do que é um grupo. Não existe o melhor: existe o que combina com os dados e com a pergunta.</p></div>\n'
      f'<div class="a9-dzg">{d_tiles}</div>\n'
      '<div class="lg-row lg-neu a9-dzl rise" style="--i:5">'
      '<p class="lg-line"><b>HDBSCAN</b> = <i>Hierarchical DBSCAN</i>, DBSCAN hierárquico · <b>SOM</b> = <i>Self-Organizing Map</i>, mapa auto-organizável</p>'
      '<p class="lg-line"><b>OPTICS</b> = <i>Ordering Points To Identify the Clustering Structure</i>, ordenar pontos para achar os grupos</p>'
      '<p class="lg-line"><b>BIRCH</b> = <i>Balanced Iterative Reducing and Clustering using Hierarchies</i>, agrupamento por hierarquias</p>'
      '<p class="lg-line"><b>Mean Shift</b> = deslocamento da média · <b>Fuzzy C-Means</b> = C-médias difuso · <b>Espectral</b> = <i>Spectral</i></p></div>\n'
      + FOOT,
      "O notebook da aula vai além dos três algoritmos: coloca 12 para disputar a mesma base. Cada um parte de uma ideia diferente do que é "
      "um grupo. Na primeira linha, os que agrupam em volta de um centro: o K-means usa a média; o K-medoids usa um cliente de verdade "
      "como centro, o medoide, e por isso um outlier não puxa o centro; o Fuzzy C-Means deixa cada cliente pertencer um pouco a cada grupo, "
      "com uma pertinência de 0 a 1; a mistura gaussiana vê cada grupo como um sino, aceita grupos em forma de elipse e dá a probabilidade "
      "de cada cliente estar em cada grupo. Na segunda linha, o SOM, uma pequena rede neural em grade em que neurônios vizinhos aprendem "
      "juntos; o BIRCH, que resume a base numa árvore numa só passada e foi feito para bases que não cabem na memória; o hierárquico, que "
      "já vimos, com o dendrograma; e o espectral, que liga os clientes parecidos num grafo e corta as ligações fracas, bom para formas "
      "curvas. Na última linha, os de densidade: o Mean Shift faz cada cliente subir a ladeira da densidade até um pico, e cada pico vira um "
      "grupo, sem dizer quantos antes; o DBSCAN, também já visto, com um só raio para a base inteira; o HDBSCAN testa todas as densidades e "
      "dispensa o raio; e o OPTICS aceita densidades variadas, mas é o mais lento. Só esses três últimos marcam ruído. Não existe o melhor "
      "algoritmo: existe o que combina com o formato dos dados e com a pergunta do negócio.")

# números do notebook 09, seção 7: média de 10 subamostras de 80% dos clientes; "igual" medido na base inteira
DISPUTA = [  # nome, silhueta, grupos, ruído (%), igual ao K-means (%)
    ("OPTICS", 0.707, 4.7, 73.1, 15.2), ("DBSCAN", 0.689, 4.4, 29.6, 82.5), ("HDBSCAN", 0.687, 4.0, 21.9, 80.8),
    ("K-medoids", 0.607, 4, 0, 99.8), ("K-means", 0.606, 4, 0, 100), ("Fuzzy C-Means", 0.606, 4, 0, 100),
    ("Mistura gaussiana", 0.606, 4, 0, 99.2), ("Espectral", 0.606, 4, 0, 99.5), ("SOM", 0.605, 4, 0, 99.5),
    ("Hierárquico", 0.604, 4, 0, 98.8), ("BIRCH", 0.598, 4.1, 0, 98.8), ("Mean Shift", 0.570, 4.8, 0, 99.2),
]
d_linhas = ""
for d_nome, d_sil, d_k, d_ru, d_ig in DISPUTA:
    d_kk = br(d_k, 0) if float(d_k).is_integer() else br(d_k, 1)
    d_rc = f'<p class="a9-dsr">{br(d_ru, 1)}%</p>' if d_ru else '<p class="a9-ds0">0%</p>'
    d_linhas += (f'<div class="a9-dsrow"><p class="r8-tm">{d_nome}</p>'
               f'<div class="a9-dsb"><div class="a9-dt a9-dst"><div class="a9-db" style="width:{100 * d_sil / 0.8:.1f}%"></div></div><p class="a9-dsv">{br(d_sil, 3)}</p></div>'
               f'<p class="a9-dsk">{d_kk}</p><div {frag("fx-in", 1)}>{d_rc}</div><p {frag("fx-in a9-dsk", 1)}>{br(d_ig, 0) if d_ig == 100 else br(d_ig, 1)}%</p></div>')
slide("pr-disputa", "neu",
      '<div class="es-toprow"><h2 class="title rise">Quem venceu?<br><span class="hl">Olhe o ruído</span></h2><p class="es-lead-r rise" style="--i:1">Silhueta média em 10 subamostras de 80% dos clientes. A conta só usa quem ganhou grupo: o ruído fica de fora.</p></div>\n'
      '<div class="r8-card a9-tcard rise" style="--i:2"><div class="a9-dsrow r8-thead"><p class="r8-th">ALGORITMO</p><p class="r8-th">SILHUETA</p><p class="r8-th">GRUPOS</p>'
      f'<p {frag("fx-in r8-th", 1)}>RUÍDO</p><p {frag("fx-in r8-th", 1)}>IGUAL AO K-MEANS</p></div>' + d_linhas + '</div>\n'
      f'<p {frag("fx-in r8-insight a9-dsi", 2)}><b>A silhueta alta veio de jogar clientes fora.</b> Sem ruído, 8 algoritmos empatam em 0,60, e o K-means fica.</p>\n'
      + FOOT,
      "A disputa do notebook. Cada algoritmo testou uma grade de parâmetros, escolheu a de maior silhueta e foi medido em 10 subamostras "
      "de 80% dos clientes. Ordenados pela silhueta, quem ganha são os três de densidade: OPTICS com 0,707, DBSCAN com 0,689 e HDBSCAN com "
      "0,687. Depois, oito algoritmos colados em 0,60, todos com 4 grupos, e o Mean Shift por último, com 0,570, porque às vezes cria um "
      "quinto grupo minúsculo. Primeiro clique: as colunas de ruído e de concordância. O OPTICS deixa 73,1% dos clientes sem grupo, o "
      "DBSCAN 29,6% e o HDBSCAN 21,9%; e a silhueta é calculada só com quem ganhou grupo, os clientes do miolo de cada nuvem. É como tirar a "
      "média da turma só com quem tirou 10. Eles também concordam pouco com o K-means: 15%, 82% e 81%. Os oito de baixo põem de 98,8% a 100% "
      "dos clientes no mesmo grupo do K-means. Segundo clique: a silhueta alta veio de jogar clientes fora. Com no máximo 5% de ruído, "
      "K-medoids, K-means e Fuzzy C-Means empatam, a diferença é menor que a variação entre as subamostras, e o K-means fica: é o mais "
      "rápido e tem predict. Como o supermercado quer uma oferta para cada cliente, ruído alto não serve; se a pergunta fosse achar "
      "clientes estranhos, como fraude, o ruído seria justamente a resposta.")

# ================================================================== 21. mapa (PCA)
pv = R["pca_var"]
PP = np.array(R["pca_pontos"])
xa, xb = PP[:, 0].min(), PP[:, 0].max()
ya, yb = PP[:, 1].min(), PP[:, 1].max()


def px_(v):
    return 70 + 650 * (v - xa) / (xb - xa)


def py_(v):
    return 720 - 650 * (v - ya) / (yb - ya)


mapa = '<path d="M50 30 V740 H740" fill="none" stroke="#121728" stroke-width="3"/>' + "".join(
    grupo_path(GRUPO_NOME[g], [(px_(a), py_(b)) for a, b, gg in PP if int(gg) == g], r=6, op=0.75) for g in range(4))
cent_map = "".join(centroide(GRUPO_NOME[g], px_(c[0]), py_(c[1]), 18) for g, c in enumerate(R["pca_centros"]))
labs = ""
for g, c in enumerate(R["pca_centros"]):
    x, y = px_(c[0]), py_(c[1])
    nome = ROTULO[GRUPO_NOME[g]]
    w = len(nome) * 16 + 30
    lx = min(max(x - w / 2, 60), 740 - w)
    labs += f'<p class="a9-clab fx-in fragment" data-fragment-index="1" style="left:{lx:.0f}px;top:{y + 30:.0f}px">{nome}</p>'
gl = "".join(f'<div class="a9-gli">{icone(n)}<p class="a9-glt">{ROTULO[n]}</p><p class="a9-gln">{PERF[n]["clientes"]} clientes</p></div>' for n in NOMES)
comp = R["pca_comp"]
slide("pr-mapa", "",
      '<div class="vz-split">\n<div class="vz-info"><h2 class="title rise">Os 4 grupos<br><span class="hl">num mapa</span></h2>\n'
      f'<p class="a9-it rise" style="--i:1">São 4 colunas: não dá para desenhar. A <b>PCA</b> espreme as 4 em 2 eixos que guardam <b>{br((pv[0] + pv[1]) * 100, 0)}%</b> da variação. Cada ponto é um cliente.</p>\n'
      f'<div class="a9-gl rise" style="--i:2">{gl}</div>\n'
      f'<div class="lg lg-neu rise" style="--i:3"><p class="lg-k">LEGENDA</p><p class="lg-i"><b>PCA</b> = <i>Principal Component Analysis</i>, análise de componentes principais</p><p class="lg-i"><b>eixo 1</b> ({br(pv[0] * 100, 0)}%): mais visitas, ticket e recência menores</p><p class="lg-i"><b>eixo 2</b> ({br(pv[1] * 100, 0)}%): mais promoção e mais dias sem vir</p></div>\n</div>\n'
      f'<div class="vz-chart r8-chart rise" style="--i:2">\n{svg(760, 792, "500 clientes no mapa da PCA, com a forma e a cor do grupo", mapa)}'
      f'{svg(760, 792, "Os quatro centróides no mapa", cent_map, cls="fx-in fragment", extra=chr(32) + "data-fragment-index=" + chr(34) + "1" + chr(34))}{labs}\n'
      '<p class="vz-cap" style="left:70px;top:752px;width:300px">EIXO 1</p><p class="vz-cap" style="left:66px;top:0px;width:300px">EIXO 2</p>\n</div>\n</div>\n' + FOOT,
      f"Como ver quatro colunas de uma vez? Não dá para desenhar quatro dimensões, então a PCA, sigla de Principal Component Analysis, "
      f"ou análise de componentes principais, cria dois eixos novos, cada um uma mistura das quatro colunas, escolhidos para guardar a "
      f"maior parte da variação: juntos, {br((pv[0] + pv[1]) * 100, 1)}%. O eixo 1, com {br(pv[0] * 100, 1)}%, cresce com as visitas e "
      f"diminui com o ticket e com os dias desde a última compra: à direita, quem vem sempre e compra pouco de cada vez. O eixo 2, com "
      f"{br(pv[1] * 100, 1)}%, cresce com a parte da compra em promoção e, um pouco, com os dias sem vir: em cima, os caçadores de ofertas e os que estão sumindo. O mapa mostra 500 clientes "
      f"sorteados, com a forma e a cor do grupo que o K-means deu, e os quatro grupos aparecem separados. No clique, os centróides e o "
      f"nome de cada grupo. A PCA é só para ver: o K-means rodou nas quatro colunas, não nos dois eixos.")

# ================================================================== 22. perfis
ACAO = {"compra do mês": "Entrega grátis e kit família no começo do mês",
        "dia a dia": "Pão e hortifrúti frescos todo dia, caixa rápido",
        "caçador de ofertas": "Cupons no App e encarte da semana",
        "sumindo": "Campanha de reativação: “sentimos sua falta”"}
cards = ""
for i, n in enumerate(NOMES):
    p = PERF[n]
    pct = p["clientes"] / R["n"] * 100
    perfil = {"compra do mês": f"família de {br(p['tamanho_familia'], 1)} pessoas<br>renda de R$ {br(p['renda_mensal'], 0)}",
              "dia a dia": f"mora a {br(p['distancia_km'], 1)} km da loja<br>família de {br(p['tamanho_familia'], 1)} pessoas",
              "caçador de ofertas": f"{br(p['canal_app'] * 100, 0)}% compram pelo App<br>{br(p['idade'], 0)} anos, em média",
              "sumindo": f"renda de R$ {br(p['renda_mensal'], 0)}<br>mora a {br(p['distancia_km'], 1)} km da loja"}[n]
    cards += (f'<div class="rise" style="--i:{i + 2}"><div class="a9-pcard fx-hi fragment" data-fragment-index="{i + 1}">'
              f'<div class="a9-phead">{icone(n, 40)}<p class="a9-ptag">{ROTULO[n]}</p></div>'
              f'<p class="a9-pn">{p["clientes"]} · {br(pct, 0)}%</p>'
              f'<div class="a9-pm"><p class="a9-pml">visitas por mês</p><p class="a9-pmv">{br(p["visitas_mes"], 1)}</p>'
              f'<p class="a9-pml">ticket médio</p><p class="a9-pmv">R$ {br(p["ticket_medio"], 0)}</p>'
              f'<p class="a9-pml">última compra</p><p class="a9-pmv">há {br(p["dias_ultima_compra"], 0)} dias</p>'
              f'<p class="a9-pml">em promoção</p><p class="a9-pmv">{br(p["pct_promocao"], 0)}%</p>'
              f'<p class="a9-pml">gasto por mês</p><p class="a9-pmv">R$ {br(p["gasto_mes"], 0)}</p></div>'
              f'<p class="a9-pp">{perfil}</p>'
              f'<div class="a9-pa"><p class="a9-pak">AÇÃO</p><p class="a9-pp">{ACAO[n]}</p></div></div></div>')
slide("pr-perfis", "neu",
      '<div class="es-toprow"><h2 class="title rise">Quem são<br><span class="hl">os 4 grupos?</span></h2><p class="es-lead-r rise" style="--i:1">O modelo dá só um número de grupo. O <b>nome</b> e a <b>ação</b> vêm da média de cada coluna por grupo, e são trabalho de gente.</p></div>\n'
      f'<div class="a9-pcards">{cards}</div>\n'
      '<p class="a9-pp rise" style="--i:6">Médias por grupo; ticket, renda, distância e gasto pela mediana. Gasto por mês = visitas × ticket.</p>\n' + FOOT,
      "Os perfis. O K-means devolve só um número para cada cliente, de 0 a 3; quem dá nome aos grupos é a gente, olhando a média de cada "
      "coluna por grupo, o groupby do notebook. Cada clique destaca um grupo. "
      + " ".join(
          f"{ROTULO[n]}: {PERF[n]['clientes']} clientes, {br(PERF[n]['clientes'] / R['n'] * 100, 0)}% da base; vêm {br(PERF[n]['visitas_mes'], 1)} vezes por mês, "
          f"gastam R$ {br(PERF[n]['ticket_medio'], 0)} por compra, a última compra foi há {br(PERF[n]['dias_ultima_compra'], 0)} dias e "
          f"{br(PERF[n]['pct_promocao'], 0)}% do valor é promoção; o gasto do mês fica perto de R$ {br(PERF[n]['gasto_mes'], 0)}. Ação sugerida: {ACAO[n].lower()}."
          for n in NOMES)
      + " Repare que o perfil, que ficou fora do agrupamento, confirma os nomes: a compra do mês tem as famílias maiores e a maior renda; "
      "o dia a dia mora perto da loja; o caçador de ofertas usa mais o App. As ações são sugestões para discutir com a turma: o agrupamento "
      "acha os grupos, e o negócio decide o que fazer com eles.")

# ================================================================== 23. salvar e classificar
nv = R["novos"]
nrows = ""
for i, c in enumerate(nv):
    n = c["nome"]
    nrows += (f'<div class="a9-nrow rise" style="--i:{i + 3}"><p class="r8-nid">{c["cliente_id"]}</p><div class="r8-nmid">'
              f'<p class="r8-np">{c["visitas_mes"]} visita{"s" if c["visitas_mes"] != 1 else ""} · ticket R$ {br(c["ticket_medio"], 0)}</p><p class="r8-np">há {c["dias_ultima_compra"]} dia{"s" if c["dias_ultima_compra"] != 1 else ""} · {br(c["pct_promocao"], 0)}% promoção</p></div>'
              f'<div class="a9-pill">{icone(n, 34)}<p>{ROTULO[n]}</p></div></div>')
slide("pr-prever", "cy-bg",
      '<div class="es-toprow"><h2 class="title rise">Salvar<br><span class="hl">e classificar</span></h2><p class="es-lead-r rise" style="--i:1">O arquivo guarda as medianas, os limites, as escalas e os <b>4 centróides</b>. Cliente novo? O predict diz o grupo do centróide mais perto.</p></div>\n'
      '<div class="r8-pv">\n<div class="r8-codecard rise" style="--i:2" style-w="700"><p class="r8-cl"><span class="r8-cm"># o Pipeline inteiro vai para um arquivo</span></p><p class="r8-cl">joblib.dump(abordagem, arquivo_modelo)</p>'
      '<p class="r8-cl"><span class="r8-cm"># em outro dia, em outro computador</span></p><p class="r8-cl">modelo = joblib.load(arquivo_modelo)</p><p class="r8-cl">grupos = modelo.predict(novos)</p>'
      '<p class="r8-cl"><span class="r8-cm"># 0, 1, 2 ou 3: o nome vem dos perfis</span></p></div>\n'
      f'<div class="r8-ncard rise" style="--i:2"><p class="vz-k">5 CLIENTES NOVOS · GRUPO DE CADA UM</p>{nrows}</div>\n</div>\n'
      '<p class="r8-callout fx-in fragment" data-fragment-index="1">O hierárquico e o DBSCAN <b>não têm predict</b>: para um cliente novo, seria preciso agrupar todo mundo de novo.</p>\n'
      + FOOT,
      "A última etapa: usar o modelo. O joblib.dump grava o Pipeline inteiro: o que o pré-processamento aprendeu (as medianas, os limites "
      "do capping e as escalas) e os quatro centróides do K-means. Em outro dia, o joblib.load carrega o arquivo, e o predict faz a regra 1 "
      "do K-means: põe cada cliente novo no grupo do centróide mais perto. O modelo devolve um número, de 0 a 3; o nome vem da tabela de "
      "perfis. Os cinco clientes novos: "
      + "; ".join(f"o {c['cliente_id']}, que vem {c['visitas_mes']} {'vez' if c['visitas_mes'] == 1 else 'vezes'} por mês e gasta R$ {br(c['ticket_medio'], 0)} por compra, cai em {ROTULO[c['nome']].lower()}" for c in nv)
      + ". No clique, uma diferença importante: o hierárquico e o DBSCAN não têm predict; para encaixar um cliente novo, teriam de agrupar "
      "a base toda outra vez. Por isso o K-means é o mais usado quando os grupos precisam ser aplicados a clientes novos todos os dias.")

# ================================================================== 24. divisória 05
divisor("sec-encerramento", "05", "Encerramento", "Resumo, dúvidas e prática", cenas.ENCERRAMENTO,
        "Início do encerramento. As linhas em 3D ondulam enquanto a câmera passeia. Vamos recapitular a aula, abrir para dúvidas e partir "
        "para a prática no notebook.")

# ================================================================== 25. resumo
RS = ["Agrupar: achar grupos sem y", "K-means: atribuir e atualizar", "Escolher k: cotovelo e silhueta", "Hierárquico, DBSCAN e perfis"]
slide("resumo", "rs-sm",
      '<h2 class="title rise">Resumo geral<br><span class="hl">e dúvidas</span></h2>\n<div class="fill">\n<div class="es-sum5">\n'
      + "".join(f'<div class="scard rise" style="--i:{i + 1}"><div class="ico"><x-icon name="Check"></x-icon></div><p class="stxt">{t}</p><p class="sst">Concluído</p></div>' for i, t in enumerate(RS))
      + '\n<div class="scard-hi rise" style="--i:5"><div class="ico"><x-icon name="Chat"></x-icon></div><p class="stxt">Dúvidas?</p><p class="sst">Agora</p></div>\n</div>\n</div>\n' + FOOT,
      f"Recapitule: agrupamento é aprendizado não supervisionado; não há y, e o modelo junta os clientes parecidos. O K-means escolhe k "
      f"centróides e repete duas regras, atribuir cada cliente ao centróide mais perto e mover cada centróide para a média do seu grupo, "
      f"até ninguém trocar de grupo. Antes, padronizar: a distância não pode depender da unidade de cada coluna. Para escolher k, o "
      f"cotovelo da inércia, a silhueta e o Davies-Bouldin; na base da aula, os três apontaram k = 4, com silhueta de {br(sil[i4], 3)}. "
      f"O hierárquico junta os parecidos passo a passo e o k sai do corte da árvore; o DBSCAN segue a densidade, acha formas curvas e "
      f"separa o ruído. Na prática, os grupos ganharam nome pelos perfis (compra do mês, dia a dia, caçador de ofertas e sumindo), e o "
      f"modelo salvo com joblib classifica clientes novos. Abra espaço para perguntas.", trans=False)

# ================================================================== 26. vamos praticar?
win = ('<rect x="0" y="0" width="744" height="600" rx="28" fill="#FFFFFF"/><path d="M28 0 H716 A28 28 0 0 1 744 28 V56 H0 V28 A28 28 0 0 1 28 0 Z" fill="#0D24D9"/>'
       '<circle cx="34" cy="28" r="8" fill="#0BF4E3"/><circle cx="60" cy="28" r="8" fill="#FFFFFF" opacity="0.5"/><circle cx="86" cy="28" r="8" fill="#FFFFFF" opacity="0.5"/><rect x="132" y="20" width="220" height="16" rx="8" fill="#FFFFFF" opacity="0.35"/>'
       + "".join(f'<rect x="{x}" y="{y}" width="336" height="240" rx="16" fill="#F1F3FF" stroke="#D5DAEE" stroke-width="2"/>' for x, y in [(24, 76), (384, 76), (24, 332), (384, 332)]))
lv = [lac["renda_mensal"], lac["pct_promocao"], lac["ticket_medio"]]
win += "".join(f'<rect x="64" y="{208 + 36 * j}" width="{200 * v / lv[0]:.1f}" height="22" rx="4" fill="#2942F2"/>' for j, v in enumerate(lv))
for k in range(4):
    pts_k = [(414 + 280 * P2[i][0] / 20, 296 - 170 * P2[i][1] / 800) for i in range(len(P2)) if fin["grupo"][i] == k]
    win += grupo_path(MAO_NOME[k], pts_k, r=4)
win += "".join(f'<rect x="{60 + 40 * j}" y="{552 - 170 * v / max(sil):.1f}" width="28" height="{170 * v / max(sil):.1f}" rx="4" fill="{"#0BF4E3" if j == i4 else "#2942F2"}"/>' for j, v in enumerate(sil))
for g in range(4):
    pts_g = [(414 + 280 * (a - xa) / (xb - xa), 552 - 170 * (b - ya) / (yb - ya)) for a, b, gg in PP[::4] if int(gg) == g]
    win += grupo_path(GRUPO_NOME[g], pts_g, r=3.5, op=0.8)
win += "".join(f'<rect x="{x}" y="{y}" width="336" height="240" rx="16" fill="none" stroke="#0BF4E3" stroke-width="6" opacity="{1 if j == 0 else 0}">'
               f'<animate attributeName="opacity" values="{";".join("1" if q == j else "0" for q in range(4))};{1 if j == 0 else 0}" dur="8s" begin="0s" repeatCount="indefinite"/></rect>'
               for j, (x, y) in enumerate([(24, 76), (384, 76), (24, 332), (384, 332)]))
PILLS = ["Lacunas e IQR", "Padronização", "K-means à mão", "Cotovelo e silhueta", "Davies-Bouldin", "Hierárquico", "DBSCAN", "Perfis e PCA", "joblib"]
COLAB = "https://colab.research.google.com/drive/1FsA50FzpC_DKy45SFMLCUZFOcHx9F-bb"
slide("praticar", "es-neu",
      f'<div class="es-pwin rise" style="--i:2">{svg(744, 600, "Janela de notebook com quatro saídas que se destacam uma de cada vez: lacunas por coluna, o K-means à mão, a silhueta para cada k com k = 4 em ciano e o mapa da PCA com os quatro grupos", win, style="display:block;width:744px;height:600px")}'
      '<p class="es-plbl" style="left:40px;top:88px">lacunas</p><p class="es-plbl" style="left:400px;top:88px">K-means, etapa a etapa</p><p class="es-plbl" style="left:40px;top:344px">silhueta por k</p><p class="es-plbl" style="left:400px;top:344px">os 4 grupos no mapa</p></div>\n'
      '<div class="es-head rise" style="--i:0"><p class="eyebrow">MÃOS NA MASSA</p><h2 class="title">Vamos<br><span class="hl">praticar?</span></h2></div>\n'
      '<div class="es-pcol">\n<p class="es-grp-s rise" style="--i:1">Abra o notebook no Google Colab: descubra os tipos de cliente, escolha o k, compare três algoritmos e classifique clientes novos.</p>\n'
      '<div class="es-ppills rise" style="--i:2">' + "".join(f'<p class="es-ppill">{p}</p>' for p in PILLS) + '</div>\n'
      f'<div class="rise" style="--i:3"><div class="es-btn2"><p class="es-btn2-t"><a href="{COLAB}" target="_blank" rel="noopener">Abrir o notebook</a></p><svg aria-label="Ícone de abrir em outra tela" width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="#0D24D9" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg"><path d="M14 4h6v6"/><path d="M20 4l-9 9"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg></div></div>\n</div>\n'
      + FOOT,
      f"Hora da prática. O botão abre no Google Colab o notebook da aula, com a base clientes_supermercado_segmentos_2025.csv: 2.000 "
      f"clientes e nenhuma coluna de grupo. O roteiro é o dos slides. Obtenção: mapa de tipos, lacunas e os outliers pelo IQR, como o "
      f"ticket de R$ {br(R['ticket_top'][0], 2)}. Por que padronizar: as distâncias entre três clientes, antes e depois. O K-means à mão, "
      f"etapa por etapa, até convergir, conferido com o KMeans do scikit-learn. Preparação: o pipeline com mediana, capping e "
      f"StandardScaler. Quantos grupos: inércia, silhueta e Davies-Bouldin para k de 2 a 8, todos apontando k = 4. Comparação: K-means, "
      f"hierárquico com dendrograma e DBSCAN. Perfis: a média de cada coluna por grupo, os nomes e o mapa da PCA. Uso: o modelo salvo "
      f"com joblib classifica 5 clientes novos. Desafio no fim do notebook: rodar com k = 3 e k = 5 e ver quais grupos se juntam ou se "
      f"dividem, e incluir a renda no agrupamento para ver o que muda. A janela à direita mostra quatro saídas do notebook, destacadas "
      f"uma de cada vez.")

# ================================================================== 27. obrigado
slide("obrigado", "closing", cenas.embed(0, 0, 1920, 1080, cenas.OBRIGADO)
      + '\n<p class="eyebrow rise">CIÊNCIA DE DADOS · Aprendizado de Máquina</p>\n<h2 class="display rise" style="--i:1">Obrigado!</h2>',
      "Encerramento da aula 09, agrupamento na prática.", trans=False)

# ------------------------------------------------------------------ grava
ORDEM = ["cover", "quiz", "pergunta", "agenda", "sec-introducao", "intro-tarefa", "intro-base",
         "sec-kmeans", "km-ideia", "km-etapas", "km-escala", "km-k", "km-metricas",
         "sec-outros", "mod-hierarquico", "mod-dbscan", "mod-comparar",
         "sec-pratica", "pr-fluxo", "pr-preparo", "pr-resultados", "pr-doze", "pr-disputa", "pr-mapa", "pr-perfis", "pr-prever",
         "sec-encerramento", "resumo", "praticar", "obrigado"]
assert set(ORDEM) == set(SLIDES), set(ORDEM) ^ set(SLIDES)
for f in os.listdir(SL):
    if f.endswith(".html") and f[:-5] not in SLIDES:
        os.remove(os.path.join(SL, f))
for k, v in SLIDES.items():
    open(os.path.join(SL, k + ".html"), "w", encoding="utf-8", newline="\n").write(v)

css_path = os.path.join(PROJ, "deck.css")
css = open(css_path, encoding="utf-8").read()
marca = "/* ---------------------------------------------------------------- deck 09: agrupamento */"
if marca in css:
    css = css[:css.index(marca)].rstrip() + "\n"
open(css_path, "w", encoding="utf-8", newline="\n").write(css.rstrip() + "\n" + CSS.strip() + "\n")

deck = {
    "v": 5,
    "attachments": {},
    "cover": "cover",
    "createdOnFiles": {"v": 1, "at": "2026-12-02T12:00:00Z"},
    "designSystems": [{"title": "Agendare Design System", "namespace": "agendare", "artifact": "https://claude.ai/artifact/5JqqxMM9WW2vAiT9bgQqLd", "version": None, "copiedAt": "2026-12-02T12:00:00Z"}],
    "faces": {"montserrat": {"family": "Montserrat", "href": "https://fonts.googleapis.com/css2?family=Montserrat:wght@300..700&display=swap"}},
    "format": {"v": 1, "shared": ["project/deck.css"]},
    "lists": "css",
    "order": ORDEM,
    "sections": {
        "s1": {"description": "Abertura: quiz de revisão, a pergunta de partida e a agenda.", "start": "cover"},
        "s2": {"description": "Introdução: aprender sem resposta certa e a base de clientes sem coluna de grupo.", "start": "sec-introducao"},
        "s3": {"description": "K-means: as duas regras, as etapas até convergir, a padronização, quantos grupos escolher e o que cada medida espera.", "start": "sec-kmeans"},
        "s4": {"description": "Outros algoritmos: o hierárquico com dendrograma, o DBSCAN por densidade e quando usar cada um.", "start": "sec-outros"},
        "s5": {"description": "Agrupamento na prática: o pipeline do notebook, a comparação, 12 algoritmos na mesma base, os perfis dos grupos e um cliente novo.", "start": "sec-pratica"},
        "s6": {"description": "Encerramento: resumo, dúvidas e prática no notebook.", "start": "sec-encerramento"},
    },
    "title": "09 - Ciência de Dados - Agrupamento na prática",
}
json.dump(deck, open(os.path.join(PROJ, "deck.json"), "w", encoding="utf-8"), ensure_ascii=False)
for k in ORDEM:
    print(f"{k:18s} {len(SLIDES[k].encode('utf-8')):6d} bytes")
print("slides:", len(ORDEM))
