"""Gera a pasta project/ do deck "10 - Ciência de Dados - Detecção de anomalias na prática".

Os números vêm de analise.py / analise.json (a base da aula, as mesmas contas do notebook 10).
Uso (com numpy, pandas e scikit-learn):
    python gerar_slides.py
Escreve project/deck.json, project/slides/*.html e acrescenta o bloco "deck 10" ao deck.css.
"""
import json
import math
import os
import sys
import warnings

warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
from sklearn.covariance import EllipticEnvelope
from sklearn.pipeline import Pipeline
from sklearn.svm import OneClassSVM

import cenas
from analise import BASE, carregar, contorno
from detectores import CONTAMINATION, INTERPRETAR, RANDOM_STATE, novo_preprocessador, padronizar

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(AQUI, "project")
SL = os.path.join(PROJ, "slides")
os.makedirs(SL, exist_ok=True)

R = carregar()
FOOT = '<div class="foot"><p class="ft">Ciência de dados · Aprendizado de Máquina</p><p class="pg"></p></div>'
FOOT_D = '<div class="foot foot-dark"><p class="ft">Ciência de dados · Aprendizado de Máquina</p><p class="pg"></p></div>'
SLIDES = {}
AZ, B6, CI, TI, CZ, LA, TN = "#2942F2", "#0D24D9", "#0BF4E3", "#121728", "#8F97B3", "#E8930C", "#D5DAEE"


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


def fx(e, n):
    """Classe da camada e (0..n-1) numa sequência de etapas por clique: a primeira sai, as do meio só enquanto atuais, a última fica."""
    kind = "fx-out" if e == 0 else ("fx-in" if e == n - 1 else "fx-now")
    return kind, max(1, e)


def forma(kind, x, y, r):
    if kind == "circ":
        return f"M{x - r:.1f} {y:.1f}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0"
    if kind == "losango":
        a = r * 1.35
        return f"M{x:.1f} {y - a:.1f}l{a:.1f} {a:.1f}l{-a:.1f} {a:.1f}l{-a:.1f} {-a:.1f}z"
    if kind == "x":
        a = r * 0.8
        return f"M{x - a:.1f} {y - a:.1f}l{2 * a:.1f} {2 * a:.1f}M{x + a:.1f} {y - a:.1f}l{-2 * a:.1f} {2 * a:.1f}"
    if kind == "check":
        return f"M{x - r:.1f} {y:.1f}l{r * 0.7:.1f} {r * 0.7:.1f}l{r * 1.3:.1f} {-r * 1.4:.1f}"
    raise ValueError(kind)


def pontos(pp, cor, r=6, op=1.0, extra=""):
    d = "".join(forma("circ", x, y, r) for x, y in pp)
    return f'<path d="{d}" fill="{cor}" fill-opacity="{op}"{extra}/>' if d else ""


def anel(x, y, r, cor=CI, w=4, dur="1.6s"):
    """Anel que pulsa em volta de um ponto (loop de opacidade)."""
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="{cor}" stroke-width="{w}">'
            f'<animate attributeName="opacity" values="0.25;1;0.25" dur="{dur}" repeatCount="indefinite"/></circle>')


def destaque(x, y, r=11):
    """O ponto anômalo: ciano com contorno azul e anel pulsando."""
    return f'<path d="{forma("circ", x, y, r)}" fill="{CI}" stroke="{B6}" stroke-width="4"/>' + anel(x, y, r + 9, B6, 3)


def lin(x0, x1, y0, y1, a, b):
    return lambda v: a + (b - a) * (v - x0) / (x1 - x0)


def elipse(centro, eixos, autov, limite, n=90):
    """Contorno da elipse de Mahalanobis² = limite, em unidades originais (itens, valor)."""
    E = np.array(eixos)
    out = []
    for t in np.linspace(0, 2 * np.pi, n):
        p = np.array(centro, dtype=float)
        for k in range(2):
            p = p + math.sqrt(autov[k] * limite) * (math.cos(t) if k == 0 else math.sin(t)) * E[:, k]
        out.append(p)
    return np.array(out)


# ------------------------------------------------------------------ dados da base (para os desenhos com pedidos reais)
df_raw = pd.read_csv(BASE)
X = padronizar(df_raw).drop(columns=[INTERPRETAR])
final = Pipeline([("pre", novo_preprocessador()),
                  ("m", EllipticEnvelope(contamination=CONTAMINATION, random_state=RANDOM_STATE, **R["aumentado"]["params"]))]).fit(X)
FLAG = final.predict(X) == -1
CONT = (df_raw[INTERPRETAR] == "Sim").to_numpy()
assert FLAG.sum() == R["final"]["marcados"] and (FLAG & CONT).sum() == R["final"]["contestados_marcados"], (FLAG.sum(), (FLAG & CONT).sum())
hm = df_raw["hora_pedido"].str.split(":", expand=True).astype(int)
HORA = (hm[0] + hm[1] / 60).to_numpy()
VAL = df_raw["valor_total"].to_numpy()
RES = {r["modelo"]: r for r in R["resultados"]}
REAIS = {r["modelo"]: r for r in R["reais"]}
CURTO = {"Elliptic Envelope": "Elliptic Envelope", "Autoencoder": "Autoencoder", "Local Outlier Factor (LOF)": "LOF",
         "One-Class SVM": "One-Class SVM", "Z-Score": "Z-Score", "Isolation Forest": "Isolation Forest", "IQR (Tukey)": "IQR (Tukey)"}
VENC = R["vencedor"]

# ------------------------------------------------------------------ CSS do deck 10
CSS = """
/* ---------------------------------------------------------------- deck 10: detecção de anomalias */
.a10-dr {display: grid; grid-template-columns: 330px 1fr 120px; gap: 18px; align-items: center;}
.a10-dl {font-size: 24px; font-weight: 600; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a10-dv {font-size: 24px; font-weight: 700; color: var(--ag-blue-600); margin: 0; white-space: nowrap; text-align: right;}
.a10-bars {display: flex; flex-direction: column; gap: 14px;}
.a10-cv {position: relative; flex: none;}
.a10-lab {position: absolute; font-size: 24px; font-weight: 600; line-height: 1.2; color: var(--ag-muted); margin: 0; white-space: nowrap;}
.a10-tag {position: absolute; font-size: 24px; font-weight: 700; line-height: 1.2; color: var(--ag-ink); margin: 0; white-space: nowrap; padding: 2px 14px; border-radius: 16px; background: rgba(255, 255, 255, 0.94);}
.a10-tag-c {background: var(--ag-cyan);}
.lg.a10-lgb {background: var(--ag-blue); box-shadow: 12px 12px 26px rgba(41, 66, 242, 0.3), -10px -10px 22px rgba(255, 255, 255, 0.95); animation: rise 480ms cubic-bezier(.2,.7,.2,1) both;}
.a10-lgb .lg-i {color: var(--ag-white);}
.a10-lgb .lg-i b {color: var(--ag-cyan);}
.a10-lgb .lg-k {box-shadow: none;}
.a10-crow {display: grid; grid-template-columns: 330px 220px 1fr 230px; align-items: center; column-gap: 24px; height: 70px; border-top: 1px solid var(--ag-line);}
.a10-crow.r8-thead {border-top: 0; height: 52px;}
.a10-crow .r8-th {text-align: left;}
.a10-rrow {display: grid; grid-template-columns: 360px 200px 330px 170px 230px 1fr; align-items: center; height: 64px; border-top: 1px solid var(--ag-line);}
.a10-rrow.r8-thead {border-top: 0; height: 52px;}
.a10-rrow .r8-th:first-child {text-align: left;}
.a10-win {background: var(--ag-cyan); padding: 2px 14px; border-radius: 16px; font-size: 20px; font-weight: 700; color: var(--ag-ink); margin: 0 0 0 12px; white-space: nowrap;}
.a10-mt {display: flex; align-items: center;}
.a10-ptab {display: flex; flex-direction: column;}
.a10-prow {display: grid; grid-template-columns: 1fr 190px 190px; align-items: center; height: 58px; border-top: 1px solid var(--ag-line);}
.a10-prow.r8-thead {border-top: 0; height: 48px;}
.a10-prow .r8-th {text-align: center;}
.a10-prow .r8-th:first-child {text-align: left;}
.a10-pl {font-size: 24px; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a10-pv {font-size: 26px; font-weight: 700; color: var(--ag-ink); margin: 0; text-align: center; white-space: nowrap;}
.a10-pv-a {color: var(--ag-blue-600);}
.a10-trow {display: grid; grid-template-columns: 112px 1fr 200px; gap: 16px; align-items: center; height: 47px; border-top: 1px solid var(--ag-line);}
.a10-tid {font-size: 24px; font-weight: 700; color: var(--ag-blue-600); margin: 0; white-space: nowrap;}
.a10-tt {font-size: 22px; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a10-ok {justify-self: end; font-size: 22px; font-weight: 700; padding: 3px 16px; border-radius: 16px; margin: 0; white-space: nowrap; background: var(--ag-cyan); color: var(--ag-ink);}
.a10-no {justify-self: end; font-size: 22px; font-weight: 700; padding: 3px 16px; border-radius: 16px; margin: 0; white-space: nowrap; background: var(--ag-tint); color: var(--ag-blue-600); box-shadow: inset 4px 4px 9px rgba(146, 156, 204, 0.45), inset -4px -4px 9px rgba(255, 255, 255, 1);}
.a10-er {justify-self: end; font-size: 22px; font-weight: 700; padding: 3px 16px; border-radius: 16px; margin: 0; white-space: nowrap; background: var(--ag-warn-soft); color: var(--ag-ink);}
.a10-ae {display: grid; grid-template-columns: 190px 1fr; column-gap: 12px; align-items: start;}
.a10-ael {display: flex; flex-direction: column;}
.a10-ael p {height: 31px; font-size: 22px; line-height: 31px; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a10-aeh {display: flex; align-items: baseline; justify-content: space-between; padding: 0 0 6px 0;}
.a10-aen {font-size: 26px; font-weight: 700; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a10-aev {font-size: 26px; font-weight: 700; padding: 2px 16px; border-radius: 16px; margin: 0; white-space: nowrap; background: var(--ag-tint); color: var(--ag-blue-600);}
.a10-aev-c {background: var(--ag-cyan); color: var(--ag-ink);}
.a10-aep {position: absolute; left: 32px; width: 696px;}
.a10-key {display: flex; gap: 28px; align-items: center;}
.a10-key p {font-size: 22px; color: var(--ag-ink); margin: 0; white-space: nowrap;}
.a10-sw {display: inline-block; width: 26px; height: 14px; border-radius: 4px; margin-right: 8px; vertical-align: middle;}
.a10-nums {display: grid; grid-template-columns: 1fr 1fr; gap: 24px;}
.a10-nums .r8-num {padding: 12px 22px;}
.a10-sv {display: grid; grid-template-columns: 130px 1fr 250px; gap: 16px; align-items: center; padding: 6px 0; border-top: 1px solid var(--ag-line);}
.a10-hc {display: flex; gap: 32px; align-items: center;}
.a10-ht {display: flex; flex-direction: column; gap: 10px;}
.a10-big {font-size: 40px; font-weight: 700; line-height: 1.1; color: var(--ag-blue-600); margin: 0; white-space: nowrap;}
"""

# ================================================================== 1. capa
slide("cover", "cover",
      cenas.embed(1000, 60, 880, 960, cenas.CAPA, still=6)
      + '\n<p class="eyebrow rise">CIÊNCIA DE DADOS - APRENDIZADO DE MÁQUINA</p>'
      + '\n<h1 class="display rise" style="--i:1">Detecção de anomalias na prática</h1>'
      + '\n<p class="pill pill-cyan rise" style="--i:2">Aula 10</p>\n' + FOOT_D,
      "Abertura da aula 10, detecção de anomalias na prática. Na animação, 170 pedidos normais formam três nuvens em 3D, e dez pedidos "
      "estranhos ficam longe delas. Uma elipse se forma em volta das nuvens: é a ideia do Elliptic Envelope, o detector que vai vencer a "
      "comparação da aula. Quem fica fora da elipse acende em ciano. Ninguém disse a nenhum pedido se ele é normal ou estranho: o modelo "
      "aprende como é o normal e aponta quem foge dele. É disso que a aula trata.")

# ================================================================== 2. quiz (revisão da aula 09)
QZ = [
    ("O que diferencia o agrupamento da classificação?",
     ["Não existe coluna de resposta (y)", "Usa mais colunas", "Só funciona com texto", "Precisa separar treino e teste"], 0,
     "No agrupamento não há y: o modelo junta os clientes parecidos sem saber a resposta. É aprendizado não supervisionado."),
    ("No K-means, a regra 2 (atualizar) faz o quê:",
     ["Sorteia novos centróides", "Leva cada centróide para a média do seu grupo", "Apaga os outliers", "Aumenta o valor de k"], 1,
     "Regra 1: cada cliente vai para o centróide mais perto. Regra 2: cada centróide vai para a média do seu grupo. Repete até parar."),
    ("Por que padronizar antes de medir distância?",
     ["Para ter menos colunas", "Para a coluna de números maiores não mandar sozinha", "Para preencher as lacunas", "Para rodar mais rápido"], 1,
     "Sem padronizar, o ticket em R$ pesava mais que as visitas só por ter números maiores. Hoje a distância volta, e a padronização também."),
    ("Silhueta perto de 1 quer dizer:",
     ["Cliente na divisa entre dois grupos", "Cliente no grupo errado", "Cliente bem no seu grupo, longe do vizinho", "Grupo com muitos clientes"], 2,
     "De −1 a 1: perto de 1, o cliente está no lugar certo; perto de 0, na divisa; negativo, estaria melhor no grupo vizinho."),
    ("Qual algoritmo marca pontos como ruído (−1)?",
     ["K-means", "Hierárquico (Ward)", "DBSCAN", "PCA"], 2,
     "O ruído do DBSCAN são os pontos que não pertencem a grupo nenhum. Hoje esses pontos viram o assunto: as anomalias."),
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
      '<p class="es-grp-n rise" style="--i:2">Revisão de<br><b>agrupamento</b></p>\n'
      '<p class="es-grp-s rise" style="--i:3">Cinco perguntas sobre a aula anterior. Avance para abrir cada pergunta e, depois, a resposta.</p>\n'
      '<div class="rise" style="--i:4"><div class="es-btn2"><p class="es-btn2-t qz-go">Quiz</p><x-icon class="qz-play" name="Play"></x-icon></div></div>\n</div>\n'
      '<div class="es-head rise" style="--i:0"><p class="eyebrow">AQUECIMENTO</p><h2 class="title">Quiz de<br><span class="hl">revisão</span></h2></div>\n'
      + FOOT + '\n<div class="qz-dim fragment" data-fragment-index="1"></div>\n' + "".join(partes),
      "Quiz de aquecimento sobre a aula anterior, agrupamento na prática, com cinco perguntas. Cada avanço abre uma pergunta em um modal "
      "sobre o slide; deixe a turma responder (A, B, C ou D) e avance de novo para destacar a alternativa correta com a explicação. "
      "Respostas: 1 A (no agrupamento não existe a coluna de resposta), 2 B (a regra 2 leva cada centróide para a média do seu grupo), "
      "3 B (sem padronizar, a coluna de números maiores manda sozinha na distância), 4 C (silhueta perto de 1: o cliente está bem no seu "
      "grupo), 5 C (o DBSCAN marca ruído com −1). A última pergunta é a ponte para hoje: os pontos que não pertencem a grupo nenhum são "
      "candidatos a anomalia.")

# ================================================================== 3. pergunta de partida
rng = np.random.default_rng(10)
idx_n = rng.choice(np.where(~FLAG)[0], 280, replace=False)
idx_f = np.where(FLAG)[0]


def sxh(h):
    return 60 + 1544 * h / 24


def syv(v):
    return 168 - 152 * (min(v, 1600) / 1600) ** 0.5


base = (f'<path d="M40 176 H1624" stroke="{TN}" stroke-width="3"/>'
        + pontos([(sxh(HORA[i]), syv(VAL[i])) for i in np.r_[idx_n, idx_f]], CZ, r=6, op=0.75))
marc = f'<path d="{"".join(forma("circ", sxh(HORA[i]), syv(VAL[i]), 8) for i in idx_f)}" fill="{CI}" stroke="{B6}" stroke-width="2.5"/>'
cont = "".join(anel(sxh(HORA[i]), syv(VAL[i]), 15, B6, 3, dur=f"{1.4 + 0.1 * (j % 5):.1f}s") for j, i in enumerate(idx_f) if CONT[i])
fm = R["final"]
slide("pergunta", "statement-slide neu",
      '<p class="eyebrow rise">PERGUNTA DE PARTIDA</p>\n'
      '<h2 class="statement rise" style="--i:1">Quais pedidos<br><span class="hl">fogem do padrão?</span></h2>\n'
      '<div class="st-strip rise" style="--i:2">'
      + svg(1664, 180, f"{len(idx_n) + len(idx_f)} pedidos sem rótulo: a hora do pedido no eixo horizontal e o valor no vertical, em escala de raiz", base)
      + svg(1664, 180, "Os pedidos que o modelo apontou como anômalos ficam em ciano", marc, cls="fx-in fragment", extra=' data-fragment-index="1"')
      + svg(1664, 180, "Anéis em volta dos pedidos apontados que, semanas depois, foram contestados", cont, cls="fx-in fragment", extra=' data-fragment-index="2"')
      + f'\n<p class="r8-scap fx-now fragment" data-fragment-index="1">Ninguém marcou nada: o modelo apontou <b>{fm["marcados"]}</b> pedidos fora do padrão, 5% da base</p>'
      f'\n<p class="r8-scap fx-in fragment" data-fragment-index="2">Semanas depois, <b>{fm["contestados_marcados"]}</b> deles foram contestados pelo dono do cartão. Como ele achou?</p>\n</div>\n' + FOOT,
      f"Pergunta que guia a aula. A faixa mostra {len(idx_n) + len(idx_f)} dos 2.000 pedidos de entrega de um supermercado: a hora do "
      f"pedido na horizontal, da meia-noite à meia-noite, e o valor na vertical. Nenhum pedido vem marcado como normal ou estranho. Repare "
      f"que quase não há pedidos de madrugada. No primeiro clique, o modelo da aula aponta {fm['marcados']} pedidos, 5% da base, como fora "
      f"do padrão: alguns têm valor muito alto, outros estão na madrugada, e outros parecem normais neste desenho, porque o estranho deles "
      f"está em colunas que a faixa não mostra. No segundo clique, os anéis: semanas depois, o dono do cartão contestou "
      f"{fm['contestados_marcados']} desses pedidos, dizendo que não fez a compra. O modelo nunca viu essa informação. Como ele achou? É o "
      f"que a aula constrói.")

# ================================================================== 4. agenda
AG = ["Introdução", "Métodos estatísticos", "Aprendizado de máquina", "Detecção na prática", "Encerramento"]
slide("agenda", "on-panel",
      '<div class="panel-left fade"></div>\n<div class="split split-panel">\n<h2 class="title rise">Agenda<br><span class="hl">da aula</span></h2>\n<div class="rows">\n'
      + "\n".join(f'<div class="row rise" style="--i:{i + 1}"><p class="num">{i + 1:02d}</p><p class="txt">{t}</p></div>' for i, t in enumerate(AG))
      + '\n</div>\n</div>\n' + FOOT,
      "Roteiro da aula 10: introdução (o que é anomalia, por que aprender o normal sem rótulo, a base de pedidos e a hora como relógio), "
      "métodos estatísticos (Z-Score, IQR e por que uma coluna por vez não basta), aprendizado de máquina (Isolation Forest, LOF, One-Class "
      "SVM e Autoencoder), detecção na prática (o pipeline do notebook, as anomalias fabricadas, as medidas, a comparação e os pedidos "
      "novos) e, no fim, o encerramento com o resumo, as dúvidas e a prática.", trans=False)


def divisor(id_, num, titulo, sub, cena, nota, still=2):
    slide(id_, "divider", cenas.embed(940, 120, 880, 840, cena, still)
          + f'\n<p class="divnum rise">{num}</p>\n<h2 class="divtitle rise" style="--i:1">{titulo}</h2>\n<p class="divsub rise" style="--i:2">{sub}</p>\n' + FOOT_D, nota)


# ================================================================== 5. divisória 01
divisor("sec-introducao", "01", "Introdução", "O que é anomalia, e por que aprender o normal", cenas.INTRO,
        "Início da introdução. Na animação, um fluxo de pedidos anda numa faixa, todos no mesmo sentido. Um pedido sai da faixa e anda ao "
        "contrário: ele acende em ciano. É a ideia da aula: aprender como o fluxo normal se comporta e apontar quem foge dele.", still=4)

# ================================================================== 6. três jeitos de fugir do padrão
J = R["juntas"]
JP = np.array(J["pontos"], dtype=float)
ELI = elipse(J["centro"], J["eixos"], J["autovalores"], J["limite2"])
ix_ = lin(0, 110, 0, 0, 20, 440)
iy_ = lin(0, 1500, 0, 0, 148, 12)
rng = np.random.default_rng(4)
# pontual: uma linha de pedidos comuns e um valor absurdo
pp = [(30 + 13 * k, 112 + rng.normal(0, 9)) for k in range(24)]
v_pont = (f'<path d="M20 140 H436" stroke="{TN}" stroke-width="3"/>' + pontos(pp, CZ, r=6)
          + destaque(410, 34))
# contextual: pedidos por hora e um pedido às 3h
hh = R["hora_hist"]
v_ctx = f'<path d="M6 142 H450" stroke="{TN}" stroke-width="3"/>' + "".join(
    f'<rect x="{8 + 18.5 * h:.1f}" y="{142 - 118 * c / max(hh):.1f}" width="14" height="{118 * c / max(hh):.1f}" rx="3" fill="{AZ}"/>' for h, c in enumerate(hh) if c)
v_ctx += destaque(8 + 18.5 * 3 + 7, 110, 9)
# combinação: itens x valor com a elipse
cpts = [(ix_(a), iy_(b)) for a, b, f_, k in JP if b < 1500]
v_cmb = (pontos(cpts, CZ, r=3.5, op=0.7)
         + f'<path d="M{" L".join(f"{ix_(max(0, a)):.1f} {iy_(min(1500, max(0, b))):.1f}" for a, b in ELI)}Z" fill="{CI}" fill-opacity="0.12" stroke="{B6}" stroke-width="3"/>'
         + destaque(ix_(J["itens"]), iy_(J["valor"]), 8))


def icard(i, passo, titulo, vis, texto, label):
    return (f'<div class="r8-card a9-icard rise" style="--i:{i}"><p class="a9-step">{passo}</p><h3 class="a9-h">{titulo}</h3>'
            f'<div class="a9-iv2">{svg(456, 160, label, vis)}</div><p class="a9-it">{texto}</p></div>')


slide("intro-tipos", "neu",
      '<div class="es-toprow"><h2 class="title rise">Três jeitos de<br><span class="hl">fugir do padrão</span></h2><p class="es-lead-r rise" style="--i:1">Anomalia é o dado que não se parece com o resto. Pode ser um <b>erro</b>, uma <b>fraude</b> ou só um caso raro, e vale olhar de perto.</p></div>\n'
      '<div class="a9-3">\n'
      + icard(2, "PONTUAL", "Um valor absurdo", v_pont, f"Um pedido de <b>R$ {br(R['valor_top'][0], 2)}</b>: alguém esqueceu a vírgula.", "Uma fila de pedidos comuns e um ponto ciano muito acima deles")
      + icard(3, "CONTEXTUAL", "Comum ali, estranho aqui", v_ctx, "Pedir às <b>3 da manhã</b> é comum num bar; num supermercado, quase ninguém pede.", "Barras com os pedidos de cada hora do dia, quase vazias de madrugada, e um ponto ciano às 3h")
      + icard(4, "DE COMBINAÇÃO", "Cada parte normal", v_cmb, f"<b>{J['itens']} itens</b> é comum; <b>R$ {br(J['valor'], 0)}</b> também. Juntos, são R$ {br(J['valor'] / J['itens'], 0)} por item.", "Pedidos por itens e valor dentro de uma elipse, e um ponto ciano fora dela")
      + '\n</div>\n'
      '<div class="lg-row a9-dzl rise" style="--i:5;grid-template-columns:1fr 1fr;gap:6px 48px;border-left:0"><p class="lg-line"><b>anomalia</b> (<i>anomaly</i>) = o que foge do padrão</p><p class="lg-line"><b>outlier</b> (ponto fora da curva) = aqui, o mesmo que anomalia</p>'
      '<p class="lg-line"><b>coletiva</b> = vários juntos: 20 pedidos de um cartão em 1 minuto</p><p class="lg-line"><b>Na segurança:</b> login às 3h, de outro país, com 6 senhas erradas</p></div>\n'
      + FOOT,
      f"O que é uma anomalia: um dado que não se parece com o resto. Também se diz outlier, ponto fora da curva. Ela pode ser um erro, uma "
      f"fraude ou só um caso raro e legítimo; o modelo aponta, e uma pessoa confere. Três jeitos de fugir do padrão. Pontual: um valor "
      f"absurdo sozinho, como o pedido de R$ {br(R['valor_top'][0], 2)} da base, que é um pedido de R$ {br(R['valor_top'][0] / 10, 2)} "
      f"digitado sem a vírgula. Contextual: o valor é normal em outro contexto, mas não neste; as barras mostram quantos pedidos chegam em "
      f"cada hora do dia, e de madrugada quase não há nenhum: um pedido às 3h é estranho num supermercado, não num bar. De combinação: cada "
      f"coluna sozinha é normal, mas a combinação não. O pedido {J['pedido_id']} tem {J['itens']} itens e R$ {br(J['valor'], 2)}; os dois "
      f"números aparecem muito na base, mas juntos dão R$ {br(J['valor'] / J['itens'], 0)} por item, quando o comum é perto de R$ 10. Esse "
      f"é o tipo mais difícil, e as fraudes da base são assim. Existe ainda a anomalia coletiva, de vários dados juntos, como 20 pedidos do "
      f"mesmo cartão em um minuto; ela pede dados em sequência e fica fora desta aula. Na segurança, o mesmo raciocínio aponta um login às "
      f"3h, de outro país, depois de seis senhas erradas.")

# ================================================================== 7. aprender o normal
balde = open(os.path.join(AQUI, "..", "08 - Ciência de Dados - Regressão na prática", "project", "slides", "intro-tarefa.html"), encoding="utf-8").read()
balde = balde[balde.index('<svg aria-label="Dois baldes'):balde.index('</svg>', balde.index('<svg aria-label="Dois baldes')) + 6]
balde = balde.replace("width:720px", "width:456px").replace('width="720"', 'width="456"').replace('viewBox="0 0 720 200"', 'viewBox="132 0 456 200"')
rng = np.random.default_rng(6)
nuvem = [(228 + rng.normal(0, 52), 100 + rng.normal(0, 30)) for _ in range(46)]
nuvem = [(min(420, max(36, x)), min(186, max(14, y))) for x, y in nuvem]
fora = [(52, 30), (412, 168), (420, 40)]
v_norm = (pontos(nuvem, CZ, r=6, op=0.85)
          + f'<ellipse cx="228" cy="100" rx="150" ry="78" fill="{CI}" fill-opacity="0.12" stroke="{B6}" stroke-width="4" stroke-dasharray="10 8">'
          f'<animate attributeName="opacity" values="0;1;1;1;0" dur="6s" repeatCount="indefinite"/></ellipse>'
          + "".join(f'<path d="{forma("circ", x, y, 9)}" fill="{CI}" stroke="{B6}" stroke-width="3"/>' + anel(x, y, 17, B6, 3) for x, y in fora))
slide("intro-tarefa", "neu",
      '<div class="es-toprow"><h2 class="title rise">Sem rótulo,<br><span class="hl">aprenda o normal</span></h2><p class="es-lead-r rise" style="--i:1">Quase nunca existe a coluna “é fraude”: a contestação chega semanas depois, e muitas nunca chegam. O modelo aprende o <b>normal</b> e aponta quem foge dele.</p></div>\n'
      '<div class="r8-two">\n'
      '<div class="r8-card rise" style="--i:2"><p class="lp-tag">SUPERVISIONADO (AULA 06)</p><h3 class="r8-q">Este pedido é fraude?</h3>'
      f'<div class="a9-iv">{balde}<p class="r8-vl" style="left:18px;top:120px;width:200px">Fraude</p><p class="r8-vl" style="left:238px;top:120px;width:200px">Normal</p></div>'
      f'<p class="r8-t">Precisa de muitos exemplos <b>rotulados</b>. Aqui são só <b>{R["contestados"]}</b> contestados em {br(R["n"], 0)}, e chegam tarde.</p></div>\n'
      '<div class="r8-card rise" style="--i:3"><p class="lp-tag">NÃO SUPERVISIONADO (HOJE)</p><h3 class="r8-q">Este pedido parece com os outros?</h3>'
      f'<div class="a9-iv">{svg(456, 200, "Uma nuvem de pedidos ganha um contorno tracejado; três pedidos ficam fora dele, em ciano", v_norm)}</div>'
      '<p class="r8-t">Aprende o normal sem rótulo e dá um <b>score</b>: quanto maior, mais estranho. Os 5% mais estranhos vão para revisão.</p></div>\n'
      '</div>\n'
      '<div class="lg-row a9-dzl rise" style="--i:4;grid-template-columns:1fr 1fr;gap:6px 48px;border-left:0"><p class="lg-line"><b>score</b> de anomalia = o quanto o pedido é estranho</p><p class="lg-line"><b>contaminação</b> (<i>contamination</i>) = a fração que se espera marcar: 5%</p>'
      '<p class="lg-line"><b>contestado</b> = o dono do cartão disse que não comprou</p><p class="lg-line"><b>y</b> (rótulo) = a resposta certa; aqui, quase não existe</p></div>\n'
      + FOOT,
      f"Por que não tratar fraude como classificação, como na aula 06? Porque quase nunca existe a coluna de resposta. Nesta base, só "
      f"{R['contestados']} dos {br(R['n'], 0)} pedidos foram contestados, ou seja, o dono do cartão disse que não fez a compra, e essa "
      f"informação chega semanas depois; muitas fraudes nem chegam a ser contestadas. Com tão poucos exemplos, e tão atrasados, um "
      f"classificador aprende pouco. A saída é inverter a pergunta: em vez de aprender como é a fraude, aprender como é o normal, que existe "
      f"aos milhares. É aprendizado não supervisionado, como o agrupamento da aula 09. O modelo dá a cada pedido um score de anomalia: "
      f"quanto maior, mais estranho. Depois, um corte: a contaminação diz que fração se espera marcar, aqui 5%, e os 5% mais estranhos vão "
      f"para uma pessoa revisar. Na animação, o contorno tracejado é o normal que o modelo aprende, e os três pontos ciano ficam fora dele.")

# ================================================================== 8. a base
lac = R["lacunas"]


def brow(nome, tag, desc, hi=False, ok=False):
    return (f'<div class="r8-brow{" r8-brow-y" if hi else ""}"><p class="r8-bn">{nome}</p><p class="tb-tag{" tb-tag-ok" if ok else ""}">{tag}</p>'
            f'<p class="r8-bd">{desc}</p></div>')


slide("intro-base", "neu",
      f'<div class="es-toprow"><h2 class="title rise">A base<br><span class="hl">da aula</span></h2><p class="es-lead-r rise" style="--i:1"><b>pedidos_app_supermercado_2025.csv</b>: {br(R["n"], 0)} pedidos de entrega de um supermercado, <b>sem coluna dizendo quem é anômalo</b>.</p></div>\n'
      '<div class="r8-two">\n'
      '<div class="r8-card r8-bcard rise" style="--i:2"><div class="a9-bhead"><p class="lp-tag">ENTRAM NA DETECÇÃO</p></div>'
      + brow("canal · forma_pagamento", "nominais", "App, Site, WhatsApp · Pix, Crédito, Débito, Dinheiro")
      + brow("hora_pedido", "cíclica", "HH:MM: vira seno e cosseno (próximo slide)")
      + brow("itens · valor_total", "discreta · contínua", "itens no carrinho · R$ com desconto · 6 sem a vírgula")
      + brow("desconto_pct · distancia_km", "contínuas", f"% de cupom · km até a loja · {lac['distancia_km']} lacunas")
      + brow("tempo_sessao_min", "contínua", f"minutos do App aberto até o pedido · {lac['tempo_sessao_min']} lacunas")
      + brow("tentativas · idade_conta", "discretas", "tentativas de pagar · dias desde o cadastro")
      + '</div>\n<div class="r8-card r8-bcard rise" style="--i:3"><div class="a9-bhead"><p class="lp-tag">FICAM DE FORA</p></div>'
      + brow("anomalia", "não existe", "é o que o modelo vai apontar", hi=True, ok=True)
      + brow("contestado", "Sim · Não", f"o dono do cartão disse que não comprou: {R['contestados']} casos")
      + brow("pedido_id", "identificador", "só identifica o pedido")
      + '<p class="r8-t" style="padding:12px 12px 0 12px">O <b>contestado</b> chega semanas depois e cobre só parte das fraudes: serve para <b>conferir</b> o modelo no fim, não para treinar.</p>'
      + '</div>\n</div>\n' + FOOT,
      f"A base da aula, no notebook: pedidos_app_supermercado_2025.csv, com 2.000 pedidos de entrega feitos pelo App, pelo Site e pelo "
      f"WhatsApp de um supermercado em 2025, e 12 colunas. Dez colunas entram na detecção: o canal e a forma de pagamento, que são "
      f"nominais; a hora do pedido, que é cíclica e vira seno e cosseno no próximo slide; os itens no carrinho e o valor total; o "
      f"desconto dos cupons e a distância até a loja; o tempo de sessão, do momento em que o App abre até o pedido fechar; as tentativas "
      f"de pagamento e a idade da conta, em dias. Não existe coluna de anomalia: é o que o modelo vai apontar. A coluna contestado fica de "
      f"fora de propósito: ela chega tarde e cobre só parte das fraudes; serve para conferir o modelo no fim. A base vem com problemas: "
      f"{lac['tempo_sessao_min']} lacunas no tempo de sessão, {lac['distancia_km']} na distância, e seis valores totais digitados sem a "
      f"vírgula, como R$ {br(R['valor_top'][0], 2)}. Esses erros também são anomalias, e o modelo deve achá-los.")

# ================================================================== 9. a hora é um relógio
he = R["hora_ex"]
# reta de 0 a 24 h
rx = lin(0, 24, 0, 0, 40, 660)
v_reta = (f'<path d="M40 120 H660" stroke="{TI}" stroke-width="3"/>'
          + "".join(f'<path d="M{rx(h):.1f} 108 V132" stroke="{TI}" stroke-width="3"/>' for h in (0, 6, 12, 18, 24))
          + f'<path d="M{rx(1):.1f} 92 V70 H{rx(23):.1f} V92" fill="none" stroke="{B6}" stroke-width="3" stroke-dasharray="8 6"/>'
          + f'<path d="{forma("circ", rx(1), 120, 11)}{forma("circ", rx(23), 120, 11)}" fill="{CI}" stroke="{B6}" stroke-width="3"/>'
          + f'<g><path d="{forma("circ", 40, 188, 8)}" fill="{AZ}"/><animateTransform attributeName="transform" type="translate" values="0 0;620 0" dur="6s" repeatCount="indefinite"/></g>')
# relógio
cxr, cyr, rr = 150, 150, 92


def ang(h):
    return 2 * math.pi * h / 24 - math.pi / 2


barras = "".join(
    f'<path d="M{cxr + (rr + 6) * math.cos(ang(h + 0.5)):.1f} {cyr + (rr + 6) * math.sin(ang(h + 0.5)):.1f}L{cxr + (rr + 6 + 44 * c / max(hh)) * math.cos(ang(h + 0.5)):.1f} {cyr + (rr + 6 + 44 * c / max(hh)) * math.sin(ang(h + 0.5)):.1f}" stroke="{AZ}" stroke-width="7" stroke-linecap="round"/>'
    for h, c in enumerate(hh) if c)
p23 = (cxr + rr * math.cos(ang(23)), cyr + rr * math.sin(ang(23)))
p01 = (cxr + rr * math.cos(ang(1)), cyr + rr * math.sin(ang(1)))
v_rel = (f'<circle cx="{cxr}" cy="{cyr}" r="{rr}" fill="none" stroke="{TI}" stroke-width="3"/>' + barras
         + f'<path d="M{cxr} {cyr - rr}V{cyr + rr}" stroke="{TI}" stroke-width="2" stroke-dasharray="6 6" opacity="0.5"/>'
         + f'<path d="M{p23[0]:.1f} {p23[1]:.1f}L{p01[0]:.1f} {p01[1]:.1f}" stroke="{B6}" stroke-width="4"/>'
         + f'<path d="{forma("circ", p23[0], p23[1], 10)}{forma("circ", p01[0], p01[1], 10)}" fill="{CI}" stroke="{B6}" stroke-width="3"/>'
         + f'<g><path d="M{cxr} {cyr}V{cyr - rr + 16}" stroke="{AZ}" stroke-width="5" stroke-linecap="round"/><animateTransform attributeName="transform" type="rotate" values="0 {cxr} {cyr};360 {cxr} {cyr}" dur="12s" repeatCount="indefinite"/></g>'
         + f'<circle cx="{cxr}" cy="{cyr}" r="7" fill="{TI}"/>')
slide("intro-hora", "neu",
      '<div class="es-toprow"><h2 class="title rise">A hora<br><span class="hl">é um relógio</span></h2><p class="es-lead-r rise" style="--i:1">Para a conta, 23h e 1h estão a 22 horas de distância. No relógio, a 2. <b>Seno e cosseno</b> põem a hora num círculo.</p></div>\n'
      '<div class="r8-two">\n'
      '<div class="r8-card rise" style="--i:2"><p class="lp-tag">COMO NÚMERO</p><h3 class="r8-q">0 a 24, numa reta</h3>'
      f'<div class="a10-cv" style="width:700px;height:200px">{svg(700, 200, "Uma reta de 0 a 24 horas; 1h e 23h ficam nas pontas, longe uma da outra; um ponto anda pela reta e salta de volta ao zero", v_reta)}'
      + "".join(f'<p class="a10-lab" style="left:{rx(h) - 30:.0f}px;top:140px;width:60px;text-align:center">{h}h</p>' for h in (0, 6, 12, 18, 24))
      + f'<p class="a10-tag" style="left:{(rx(1) + rx(23)) / 2 - 60:.0f}px;top:20px">{br(he["23_01_bruto"], 0)} de distância</p></div>'
      '<p class="r8-t">A madrugada fica partida nas <b>duas pontas</b>, e 23h59 parece longe de 00h01.</p></div>\n'
      '<div class="r8-card rise" style="--i:3"><p class="lp-tag">NO RELÓGIO</p><h3 class="r8-q">Seno e cosseno: uma volta</h3>'
      f'<div class="a10-hc"><div class="a10-cv" style="width:300px;height:300px">{svg(300, 300, "Um relógio de 24 horas com barras de pedidos por hora, quase vazias de madrugada; 23h e 1h ficam vizinhas; um ponteiro gira", v_rel)}</div>'
      f'<div class="a10-ht"><p class="r8-v">23h e 1h: <b>{br(he["23_01_ciclico"], 2)}</b></p><p class="r8-v">13h e 15h: <b>{br(he["13_15_ciclico"], 2)}</b></p><p class="r8-v">12h e 0h: <b>{br(he["12_00_ciclico"], 0)}</b>, o máximo</p>'
      '<p class="r8-s">As barras são os pedidos de cada hora: quase nada de madrugada.</p></div></div></div>\n'
      '</div>\n'
      '<div class="lg-row lg-neu rise" style="--i:4"><p class="lg-line"><b>hora_sin</b> = sen(2π·h/24) · <b>hora_cos</b> = cos(2π·h/24)</p><p class="lg-line"><b>h</b> = hora com os minutos: 19h30 vira 19,5</p>'
      '<p class="lg-line"><b>π</b> (pi) ≈ 3,14; 2π = uma volta inteira</p><p class="lg-line"><b>sen</b> (seno) e <b>cos</b> (cosseno) = as duas coordenadas no círculo</p></div>\n'
      + FOOT,
      f"Um detalhe que faz diferença na detecção: a hora. Se a hora entra como número de 0 a 24, 23h e 1h ficam a 22 horas de distância, e a "
      f"madrugada fica partida nas duas pontas da reta. Na animação da esquerda, o ponto anda pela reta e, à meia-noite, salta de volta ao "
      f"zero: para o modelo, 23h59 e 00h01 parecem quase opostos. A solução é pôr a hora num relógio: cada hora vira um ponto no círculo, "
      f"com duas coordenadas, o seno e o cosseno de 2π vezes h sobre 24, em que h é a hora com os minutos e 2π é uma volta inteira. No "
      f"círculo, 23h e 1h ficam a {br(he['23_01_ciclico'], 2)} de distância, a mesma de 13h e 15h; o máximo é {br(he['12_00_ciclico'], 0)}, "
      f"entre meio-dia e meia-noite, em lados opostos. As barras em volta do relógio são os pedidos de cada hora: a madrugada quase vazia é "
      f"o que vai deixar os pedidos de 3h estranhos. No notebook, a hora_pedido vira as colunas hora_sin e hora_cos.")

# ================================================================== 10. divisória 02
divisor("sec-estatisticos", "02", "Métodos estatísticos", "Uma coluna por vez: quanto cada valor se afasta do meio", cenas.ESTAT,
        "Início dos métodos estatísticos. A animação é um sino, a distribuição normal, em malha de pontos. No chão, três anéis marcam 1, 2 e "
        "3 desvios padrão a partir do centro. Os pedidos além do terceiro anel acendem em ciano: é a regra do Z-Score, o primeiro método "
        "desta parte.", still=3)

# ================================================================== 11. Z-Score
Z = R["z"]
zx = lin(0, 1500, 0, 0, 90, 720)
hist, bordas = np.histogram(np.clip(VAL, 0, 1499), bins=30, range=(0, 1500))
zy = lambda c: 700 - 560 * (c / hist.max()) ** 0.5
zbase = (f'<path d="M90 60 V700 H730" fill="none" stroke="{TI}" stroke-width="3"/>'
         + "".join(f'<rect x="{zx(bordas[k]) + 2:.1f}" y="{zy(c):.1f}" width="{zx(bordas[k + 1]) - zx(bordas[k]) - 4:.1f}" height="{700 - zy(c):.1f}" rx="3" fill="{AZ}"/>' for k, c in enumerate(hist) if c)
         + f'<path d="M{zx(Z["limite_classico"]):.1f} 80 V700" stroke="{TI}" stroke-width="4" stroke-dasharray="12 8"/>'
         + f'<path d="M700 640 l24 0 m-10 -10 l10 10 l-10 10" fill="none" stroke="{TI}" stroke-width="3"/>'
         + destaque(zx(Z["exemplo"]["valor"]), 690, 11))
lim_sem = Z["media_sem_erros"] + 3 * Z["desvio_sem_erros"]
zl1 = svg(760, 792, "Limite do z clássico sem os seis erros de digitação", f'<path d="M{zx(lim_sem):.1f} 80 V700" stroke="{B6}" stroke-width="4" stroke-dasharray="6 6"/>',
          cls="fx-now fragment", extra=' data-fragment-index="1"')
zl2 = svg(760, 792, "Limite do z robusto e a faixa marcada à direita dele",
          f'<rect x="{zx(Z["limite_robusto"]):.1f}" y="80" width="{720 - zx(Z["limite_robusto"]):.1f}" height="620" fill="{CI}" fill-opacity="0.18"/>'
          f'<path d="M{zx(Z["limite_robusto"]):.1f} 80 V700" stroke="{B6}" stroke-width="5"/>', cls="fx-in fragment", extra=' data-fragment-index="2"')
ZT = [("Z clássico", [f"média R$ {br(Z['media'], 2)} · desvio R$ {br(Z['desvio'], 2)}", f"limite: média + 3 desvios = R$ {br(Z['limite_classico'], 2)}"],
       f"Marca {Z['marca_classico']} pedidos. O {Z['exemplo']['pedido_id']} (R$ {br(Z['exemplo']['valor'], 2)}) tem z = {br(Z['exemplo']['z_classico'], 2)} e passa."),
      ("Os erros inflam o desvio", [f"sem os 6 erros: desvio R$ {br(Z['desvio_sem_erros'], 2)}", f"os erros esticam o desvio em {br((Z['desvio'] / Z['desvio_sem_erros'] - 1) * 100, 0)}%"],
       "Um outlier esconde outros: é o efeito máscara."),
      ("Z robusto", [f"mediana R$ {br(Z['mediana'], 2)} · MAD × 1,4826 = R$ {br(Z['mad'], 2)}", f"limite (z = 3,5): R$ {br(Z['limite_robusto'], 2)} · o {Z['exemplo']['pedido_id']}: z = {br(Z['exemplo']['z_robusto'], 2)}"],
       f"Agora pega o {Z['exemplo']['pedido_id']}, mas marca {Z['marca_robusto']} pedidos ({br(Z['marca_robusto'] / R['n'] * 100, 1)}%): compra do mês também é cara.")]
ztx = ""
for e, (big, vs, s) in enumerate(ZT):
    kind, idx = fx(e, 3)
    ztx += (f'<div class="r8-etx {kind} fragment" data-fragment-index="{idx}" style="width:840px"><p class="r8-k">PASSO {e + 1} DE 3</p><p class="r8-big">{big}</p>'
            + "".join(f'<p class="r8-v">{v}</p>' for v in vs) + f'<p class="r8-s">{s}</p></div>')
slide("est-zscore", "",
      '<div class="vz-split">\n<div class="vz-info"><h2 class="title rise">Z-Score:<br><span class="hl">quantos desvios?</span></h2>\n'
      '<p class="a9-it rise" style="--i:1">O <b>z</b> diz a quantos desvios padrão o valor está da média. Passou de 3, é suspeito.</p>\n'
      f'<div class="r8-gd rise" style="--i:2;height:250px">{ztx}</div>\n'
      '<div class="lg lg-neu a10-lgb rise" style="--i:3"><p class="lg-k">LEGENDA</p><p class="lg-i"><b>z</b> = (x − μ) / σ · <b>x</b> = valor · <b>μ</b> = média</p><p class="lg-i"><b>σ</b> = desvio padrão · <b>MAD</b> = desvio absoluto mediano</p><p class="lg-i"><b>MAD</b> em inglês: <i>Median Absolute Deviation</i></p><p class="lg-i"><b>z robusto</b> = (x − mediana) / (1,4826 · MAD)</p></div>\n</div>\n'
      f'<div class="vz-chart r8-chart rise" style="--i:2">\n{svg(760, 792, "Histograma do valor dos pedidos, com a altura em escala de raiz, a linha do limite clássico e o pedido 101940 marcado em ciano", zbase)}{zl1}{zl2}\n'
      '<p class="vz-cap" style="left:106px;top:22px;width:420px">PEDIDOS (ESCALA DE RAIZ)</p>\n'
      f'<p class="vz-cap" style="left:330px;top:744px;width:420px;text-align:right">VALOR DO PEDIDO (R$)</p>\n'
      + "".join(f'<p class="r8-ax" style="left:{zx(v) - 40:.0f}px;top:708px;width:80px;text-align:center">{br(v, 0)}</p>' for v in (0, 500, 1000, 1500))
      + f'<p class="a10-tag" style="left:{zx(Z["limite_classico"]) + 12:.0f}px;top:96px">clássico</p>'
      + f'<p class="a10-tag a10-tag-c fx-in fragment" data-fragment-index="2" style="left:{zx(Z["limite_robusto"]) + 12:.0f}px;top:96px">robusto</p>'
      + f'<p class="a10-tag" style="left:{zx(Z["exemplo"]["valor"]) - 130:.0f}px;top:612px">{Z["exemplo"]["pedido_id"]}</p>'
      + '<p class="a10-lab" style="left:560px;top:556px">4 acima</p><p class="a10-lab" style="left:560px;top:586px">de R$ 1.500</p>\n</div>\n</div>\n' + FOOT,
      f"O Z-Score, o método mais simples. O z de um valor é quantos desvios padrão ele está da média: z igual a x menos μ, dividido por σ, "
      f"em que x é o valor do pedido, μ a média e σ o desvio padrão. A regra comum: passou de 3, é suspeito. O gráfico é o histograma do "
      f"valor dos pedidos, com a altura em escala de raiz para os poucos pedidos caros aparecerem. Passo 1: na coluna valor_total, a média "
      f"é R$ {br(Z['media'], 2)} e o desvio R$ {br(Z['desvio'], 2)}; o limite, média mais 3 desvios, fica em R$ "
      f"{br(Z['limite_classico'], 2)}. O z clássico marca {Z['marca_classico']} pedidos. O pedido {Z['exemplo']['pedido_id']}, de R$ "
      f"{br(Z['exemplo']['valor'], 2)} com só {Z['exemplo']['itens']} itens, tem z = {br(Z['exemplo']['z_classico'], 2)} e passa. Passo "
      f"2, por quê: os seis valores digitados sem a vírgula esticam o desvio. Sem eles, o desvio seria R$ {br(Z['desvio_sem_erros'], 2)}, e "
      f"o limite cairia para R$ {br(lim_sem, 2)}, a linha tracejada azul. É o efeito máscara: um outlier esconde os outros. Passo 3, o z "
      f"robusto troca a média pela mediana, R$ {br(Z['mediana'], 2)}, e o desvio pelo MAD, o desvio absoluto mediano, multiplicado por "
      f"1,4826 para ficar na mesma escala do desvio padrão: R$ {br(Z['mad'], 2)}. Com o limite usual de 3,5, a linha fica em R$ "
      f"{br(Z['limite_robusto'], 2)}, e o {Z['exemplo']['pedido_id']} tem z = {br(Z['exemplo']['z_robusto'], 2)}: agora ele é pego. Mas "
      f"a faixa ciano marca {Z['marca_robusto']} pedidos, {br(Z['marca_robusto'] / R['n'] * 100, 1)}% da base: a compra do mês, com 50 "
      f"itens, também é cara e não tem nada de estranho. Olhando uma coluna só, o método não tem como saber.")

# ================================================================== 12. IQR
CQ = R["iqr_cercas"]
cv_ = CQ["valor_total"]                         # q1, q3, iqr, cerca baixa, cerca alta, min, mediana, max
bx = lin(0, 1500, 0, 0, 20, 680)
out_v = VAL[VAL > cv_[4]]
rng = np.random.default_rng(12)
bplot = (f'<path d="M20 150 H690" stroke="{TI}" stroke-width="3"/>'
         + "".join(f'<path d="M{bx(v):.1f} 142 V158" stroke="{TI}" stroke-width="3"/>' for v in (0, 500, 1000, 1500))
         + f'<path d="M{bx(cv_[5]):.1f} 70 H{bx(cv_[0]):.1f} M{bx(cv_[1]):.1f} 70 H{bx(VAL[VAL <= cv_[4]].max()):.1f} M{bx(cv_[5]):.1f} 54 V86 M{bx(VAL[VAL <= cv_[4]].max()):.1f} 54 V86" stroke="{TI}" stroke-width="3"/>'
         + f'<rect x="{bx(cv_[0]):.1f}" y="40" width="{bx(cv_[1]) - bx(cv_[0]):.1f}" height="60" rx="8" fill="{AZ}"/>'
         + f'<path d="M{bx(cv_[6]):.1f} 40 V100" stroke="#FFFFFF" stroke-width="4"/>'
         + f'<path d="M{bx(cv_[4]):.1f} 20 V130" stroke="{B6}" stroke-width="4" stroke-dasharray="10 7"><animate attributeName="opacity" values="0.35;1;0.35" dur="2.4s" repeatCount="indefinite"/></path>'
         + f'<path d="{"".join(forma("circ", bx(min(v, 1490)), 70 + rng.uniform(-22, 22), 6) for v in out_v)}" fill="{CI}" stroke="{B6}" stroke-width="2"/>')
ORDEM_IQR = [("tentativas_pagamento", "tentativas"), ("idade_conta_dias", "idade da conta"), ("distancia_km", "distância"), ("valor_total", "valor total"),
             ("tempo_sessao_min", "tempo de sessão"), ("desconto_pct", "desconto"), ("itens", "itens")]
io = R["iqr_outliers"]
iq_rows = "".join(
    f'<div class="a10-dr"><p class="a10-dl">{nome}</p><div class="a9-dt"><div class="a9-db{" a9-db-c" if c == "tentativas_pagamento" else ""}" style="width:{100 * io[c] / max(io.values()):.1f}%"></div></div><p class="a10-dv">{io[c]}</p></div>'
    for c, nome in ORDEM_IQR)
qualquer = int(np.any([(df_raw[c] < CQ[c][3]) | (df_raw[c] > CQ[c][4]) for c, _ in ORDEM_IQR], axis=0).sum())
assert qualquer == 523, qualquer
slide("est-iqr", "neu",
      '<div class="es-toprow"><h2 class="title rise">IQR:<br><span class="hl">as cercas de Tukey</span></h2><p class="es-lead-r rise" style="--i:1">Q1 e Q3 cercam os 50% do meio. Quem passa de <b>1,5 IQR</b> além deles está fora da cerca. Sem média e sem desvio: o erro não puxa a cerca.</p></div>\n'
      '<div class="r8-two">\n'
      '<div class="r8-card rise" style="--i:2"><p class="lp-tag">VALOR TOTAL (R$)</p>'
      f'<div class="a10-cv" style="width:700px;height:200px">{svg(700, 200, "Diagrama de caixa do valor total: a caixa vai de Q1 a Q3, a cerca tracejada fica em R$ 750,95 e os pedidos além dela aparecem em ciano", bplot)}'
      + "".join(f'<p class="a10-lab" style="left:{bx(v) - 40:.0f}px;top:164px;width:80px;text-align:center">{br(v, 0)}</p>' for v in (0, 500, 1000, 1500))
      + f'<p class="a10-tag" style="left:{bx(cv_[4]) + 10:.0f}px;top:0px">cerca: R$ {br(cv_[4], 2)}</p></div>'
      f'<p class="r8-t">Q1 = R$ {br(cv_[0], 2)} · Q3 = R$ {br(cv_[1], 2)} · IQR = R$ {br(cv_[2], 2)}. Cerca = Q3 + 1,5 × IQR. <b>{io["valor_total"]}</b> pedidos ficam além dela.</p></div>\n'
      '<div class="r8-card rise" style="--i:3"><p class="lp-tag">FORA DA CERCA, POR COLUNA</p>'
      f'<div class="a10-bars">{iq_rows}</div>'
      f'<p class="r8-t fx-in fragment" data-fragment-index="1">Em alguma coluna: <b>{qualquer} pedidos ({br(qualquer / R["n"] * 100, 1)}%)</b>. Nas tentativas, Q1 = Q3 = 1: toda 2ª tentativa vira outlier.</p></div>\n'
      '</div>\n'
      '<div class="lg-row lg-neu rise" style="--i:4"><p class="lg-line"><b>Q1</b> (1º quartil) = 25% dos pedidos ficam abaixo</p><p class="lg-line"><b>Q3</b> (3º quartil) = 75% dos pedidos ficam abaixo</p>'
      '<p class="lg-line"><b>IQR</b> (<i>Interquartile Range</i>) = intervalo interquartil, Q3 − Q1</p><p class="lg-line"><b>cercas</b> = Q1 − 1,5 × IQR e Q3 + 1,5 × IQR</p></div>\n'
      + FOOT,
      f"O IQR, as cercas de Tukey, que já apareceram na limpeza de dados. Q1 é o primeiro quartil, o valor com 25% dos pedidos abaixo; Q3, o "
      f"terceiro, com 75% abaixo. O IQR, de Interquartile Range, intervalo interquartil, é Q3 menos Q1: a largura dos 50% do meio. As cercas "
      f"ficam 1,5 IQR abaixo de Q1 e acima de Q3. No valor total, Q1 é R$ {br(cv_[0], 2)}, Q3 é R$ {br(cv_[1], 2)}, o IQR é R$ "
      f"{br(cv_[2], 2)}, e a cerca de cima fica em R$ {br(cv_[4], 2)}; a de baixo seria negativa, então não pega ninguém. Como os quartis "
      f"não usam média nem desvio, os erros de digitação não puxam a cerca, ao contrário do Z-Score. {io['valor_total']} pedidos ficam além "
      f"dela. À direita, quantos pedidos ficam fora da cerca em cada coluna. No clique, o problema: somando as colunas, {qualquer} pedidos, "
      f"{br(qualquer / R['n'] * 100, 1)}% da base, ficam fora de alguma cerca. É alarme demais para alguém revisar. O pior caso são as "
      f"tentativas de pagamento: quase todo mundo paga na primeira, então Q1 e Q3 valem 1, o IQR é zero, e qualquer segunda tentativa já "
      f"vira outlier, {io['tentativas_pagamento']} pedidos. De novo, o método olha uma coluna por vez.")

# ================================================================== 13. uma coluna por vez não basta
jx = lin(0, 110, 0, 0, 90, 720)
jy = lin(0, 1500, 0, 0, 700, 80)
jn = [(jx(a), jy(b)) for a, b, f_, k in JP if not f_]
jf = [(jx(a), jy(min(b, 1490))) for a, b, f_, k in JP if f_ and not k]
jbase = (f'<path d="M90 60 V700 H730" fill="none" stroke="{TI}" stroke-width="3"/>'
         + f'<rect x="90" y="{jy(J["cercas_valor"][1]):.1f}" width="{jx(J["cercas_itens"][1]) - 90:.1f}" height="{700 - jy(J["cercas_valor"][1]):.1f}" fill="{AZ}" fill-opacity="0.07"/>'
         + f'<path d="M{jx(J["cercas_itens"][1]):.1f} 80 V700 M90 {jy(J["cercas_valor"][1]):.1f} H720" stroke="{TI}" stroke-width="3" stroke-dasharray="10 8"/>'
         + pontos(jn + jf, CZ, r=5, op=0.8))
el_pts = " L".join(f"{jx(min(110, max(0, a))):.1f} {jy(min(1500, max(0, b))):.1f}" for a, b in ELI)
jl1 = svg(760, 792, "A elipse do Elliptic Envelope em volta dos pedidos comuns; os pedidos fora dela ficam azuis",
          f'<path d="M{el_pts}Z" fill="{CI}" fill-opacity="0.16" stroke="{B6}" stroke-width="4"/>' + pontos(jf, AZ, r=6),
          cls="fx-in fragment", extra=' data-fragment-index="1"')
jl2 = svg(760, 792, f"O pedido {J['pedido_id']} em ciano, dentro das duas cercas e fora da elipse", destaque(jx(J["itens"]), jy(J["valor"]), 12),
          cls="fx-in fragment", extra=' data-fragment-index="2"')
JT = [("Coluna por coluna", [f"{J['itens']} itens: dentro da cerca (até {br(J['cercas_itens'][1], 1)})", f"R$ {br(J['valor'], 2)}: dentro da cerca (até R$ {br(J['cercas_valor'][1], 2)})"],
       "O retângulo tracejado é o que o IQR aceita: o pedido passa."),
      ("As duas juntas", ["mais itens, mais R$: os pedidos seguem a diagonal", "a elipse aprende essa forma e ignora os extremos"],
       "É o Elliptic Envelope, o envelope elíptico."),
      (f"O pedido {J['pedido_id']}", [f"R$ {br(J['valor'] / J['itens'], 0)} por item; o comum é perto de R$ 10", f"distância de Mahalanobis² = {br(J['mahal2'], 0)}; limite = {br(J['limite2'], 0)}"],
       "Fora da elipse: anomalia de combinação.")]
jtx = ""
for e, (big, vs, s) in enumerate(JT):
    kind, idx = fx(e, 3)
    jtx += (f'<div class="r8-etx {kind} fragment" data-fragment-index="{idx}" style="width:840px"><p class="r8-k">PASSO {e + 1} DE 3</p><p class="r8-big">{big}</p>'
            + "".join(f'<p class="r8-v">{v}</p>' for v in vs) + f'<p class="r8-s">{s}</p></div>')
slide("est-juntas", "",
      '<div class="vz-split">\n<div class="vz-info"><h2 class="title rise">Uma coluna por vez<br><span class="hl">não basta</span></h2>\n'
      '<p class="a9-it rise" style="--i:1">Itens e valor andam juntos. Olhar as duas colunas ao mesmo tempo revela o pedido que cada cerca, sozinha, deixa passar.</p>\n'
      f'<div class="r8-gd rise" style="--i:2;height:250px">{jtx}</div>\n'
      '<div class="lg lg-neu a10-lgb rise" style="--i:3"><p class="lg-k">LEGENDA</p><p class="lg-i"><b>Mahalanobis</b> = distância em desvios, seguindo a elipse</p><p class="lg-i"><b>MCD</b> = covariância de determinante mínimo</p><p class="lg-i">em inglês: <i>Minimum Covariance Determinant</i></p><p class="lg-i"><b>covariância</b> = o quanto duas colunas andam juntas</p></div>\n</div>\n'
      f'<div class="vz-chart r8-chart rise" style="--i:2">\n{svg(760, 792, f"{len(JP)} pedidos por itens e valor, com as cercas do IQR tracejadas", jbase)}{jl1}{jl2}\n'
      '<p class="vz-cap" style="left:106px;top:22px;width:420px">VALOR DO PEDIDO (R$)</p>\n'
      '<p class="vz-cap" style="left:330px;top:744px;width:420px;text-align:right">ITENS NO CARRINHO</p>\n'
      + "".join(f'<p class="r8-ax" style="left:{jx(v) - 30:.0f}px;top:708px;width:60px;text-align:center">{v}</p>' for v in (0, 25, 50, 75, 100))
      + "".join(f'<p class="r8-ax" style="left:0px;top:{jy(v) - 15:.0f}px;width:80px;text-align:right">{br(v, 0)}</p>' for v in (0, 500, 1000, 1500))
      + f'<p class="a10-tag a10-tag-c fx-in fragment" data-fragment-index="2" style="left:{jx(J["itens"]) + 24:.0f}px;top:{jy(J["valor"]) - 64:.0f}px">{J["pedido_id"]}: {J["itens"]} itens, R$ {br(J["valor"], 2)}</p>\n</div>\n</div>\n' + FOOT,
      f"Por que uma coluna por vez não basta. O gráfico mostra {len(JP)} pedidos sorteados: itens no carrinho na horizontal e valor na "
      f"vertical. Os dois andam juntos: mais itens, mais reais, e os pedidos seguem uma diagonal. As linhas tracejadas são as cercas do IQR "
      f"de cada coluna; o retângulo é o que elas aceitam. Passo 1: o pedido {J['pedido_id']} tem {J['itens']} itens, dentro da cerca de "
      f"itens, que vai até {br(J['cercas_itens'][1], 1)}, e R$ {br(J['valor'], 2)}, dentro da cerca de valor, até R$ "
      f"{br(J['cercas_valor'][1], 2)}. Para o IQR e para o Z-Score, ele é normal. Passo 2: o Elliptic Envelope, envelope elíptico, olha as "
      f"duas colunas juntas e desenha uma elipse em volta do normal, seguindo a diagonal. Para a elipse não ser puxada pelos extremos, ele "
      f"usa o MCD, Minimum Covariance Determinant: calcula a média e a covariância só com o miolo mais compacto dos dados. A covariância diz "
      f"o quanto as colunas andam juntas. Os pontos azuis são os que ficam fora da elipse. Passo 3: o pedido {J['pedido_id']} paga R$ "
      f"{br(J['valor'] / J['itens'], 0)} por item, quando o comum fica perto de R$ 10. A distância de Mahalanobis, que mede em “desvios” "
      f"na direção da elipse, ao quadrado, vale {br(J['mahal2'], 0)}, e o limite que deixa 5% de fora é {br(J['limite2'], 0)}: ele está "
      f"muito fora. É uma anomalia de combinação, o tipo das fraudes da base. A partir daqui, os métodos olham todas as colunas juntas.")

# ================================================================== 14. divisória 03
divisor("sec-ml", "03", "Aprendizado de máquina", "Isolar, comparar vizinhos, cercar e reconstruir: todas as colunas juntas", cenas.IFOREST,
        "Início dos métodos de aprendizado de máquina. A animação é o Isolation Forest em 3D: 70 pedidos numa caixa e um pedido estranho, "
        "em ciano. A cada etapa, um plano corta a caixa numa coluna sorteada, e fica só o lado do pedido estranho. Quando ele fica sozinho, "
        "a contagem de cortes aparece, e tudo recomeça com outro sorteio. Poucos cortes até ficar sozinho quer dizer anômalo.", still=6)

# ================================================================== 15. Isolation Forest: os cortes
IF = R["iforest"]
FP = np.array(IF["pontos"])
FR = np.array(IF["real"])
fmu, fsd = FR.mean(axis=0), FR.std(axis=0)
cx0 = IF["cortes_anomalo"][0]["caixa"]
fxm = lin(cx0[0], cx0[1], 0, 0, 100, 710)
fym = lin(cx0[2], cx0[3], 0, 0, 690, 90)
ian, inn = IF["anomalo"], IF["normal"]
fbase = (f'<path d="M80 60 V700 H730" fill="none" stroke="{TI}" stroke-width="3"/>'
         + pontos([(fxm(a), fym(b)) for k, (a, b) in enumerate(FP) if k not in (ian, inn)], CZ, r=7, op=0.85)
         + f'<path d="{forma("circ", fxm(FP[inn][0]), fym(FP[inn][1]), 11)}" fill="{AZ}" stroke="{TI}" stroke-width="3"/>'
         + f'<path d="{forma("circ", fxm(FP[ian][0]), fym(FP[ian][1]), 11)}" fill="{CI}" stroke="{B6}" stroke-width="4"/>')


def corte_d(c):
    x0, x1, y0, y1 = c["caixa"]
    if c["eixo"] == 0:
        return f"M{fxm(c['valor']):.1f} {fym(y0):.1f}V{fym(y1):.1f}"
    return f"M{fxm(x0):.1f} {fym(c['valor']):.1f}H{fxm(x1):.1f}"


def caixa_r(b, alvo):
    x0, x1, y0, y1 = b
    return (f'<rect x="{fxm(x0):.1f}" y="{fym(y1):.1f}" width="{fxm(x1) - fxm(x0):.1f}" height="{fym(y0) - fym(y1):.1f}" fill="{CI}" fill-opacity="0.16" stroke="{B6}" stroke-width="3" stroke-dasharray="10 7"/>'
            + anel(fxm(FP[alvo][0]), fym(FP[alvo][1]), 22, B6, 4))


ca_, cn_ = IF["cortes_anomalo"], IF["cortes_normal"]
assert len(ca_) == 2 and len(cn_) == 8
FL_ = [("Sorteio", caixa_r(cx0, ian), "", ["A árvore sorteia uma coluna (itens ou valor)", "e um ponto de corte entre o mínimo e o máximo"], "Quantos cortes até um pedido ficar sozinho?"),
       ("Corte 1", caixa_r(ca_[0]["caixa_depois"], ian), corte_d(ca_[0]), [f"fica o lado do pedido {J['pedido_id']}", f"restam {ca_[0]['restam']} pedidos na caixa"], "Um corte tirou quase um terço."),
       ("Isolado em 2 cortes", caixa_r(ca_[1]["caixa_depois"], ian), corte_d(ca_[0]) + corte_d(ca_[1]), [f"o {J['pedido_id']} ficou sozinho", "longe da nuvem, qualquer corte o separa"], "Poucos cortes: anômalo."),
       ("Comum: cortes 1 a 4", caixa_r(cn_[3]["caixa_depois"], inn), "".join(corte_d(c) for c in cn_[:4]), [f"{int(FR[inn][0])} itens, R$ {br(FR[inn][1], 2)}", f"depois de 4 cortes, restam {cn_[3]['restam']}"], "No meio da nuvem, cada corte tira pouca gente."),
       ("Isolado em 8 cortes", caixa_r(cn_[7]["caixa_depois"], inn), "".join(corte_d(c) for c in cn_), ["o pedido comum precisou de 8 cortes", "4 vezes mais que o estranho"], "Mais cortes: mais normal.")]
fcam, ftx = "", ""
for e, (big, cx_, cuts, vs, s) in enumerate(FL_):
    kind, idx = fx(e, len(FL_))
    fcam += svg(760, 792, f"Etapa {e + 1} de {len(FL_)}: {big}", cx_ + (f'<path d="{cuts}" stroke="{B6}" stroke-width="5"/>' if cuts else ""),
                cls=f"{kind} fragment", extra=f' data-fragment-index="{idx}"')
    ftx += (f'<div class="r8-etx {kind} fragment" data-fragment-index="{idx}" style="width:840px"><p class="r8-k">ETAPA {e + 1} DE {len(FL_)}</p><p class="r8-big">{big}</p>'
            + "".join(f'<p class="r8-v">{v}</p>' for v in vs) + f'<p class="r8-s">{s}</p></div>')
fticks = ("".join(f'<p class="r8-ax" style="left:{fxm((v - fmu[0]) / fsd[0]) - 30:.0f}px;top:708px;width:60px;text-align:center">{v}</p>' for v in (0, 20, 40, 60) if cx0[0] <= (v - fmu[0]) / fsd[0] <= cx0[1])
          + "".join(f'<p class="r8-ax" style="left:0px;top:{fym((v - fmu[1]) / fsd[1]) - 15:.0f}px;width:72px;text-align:right">{br(v, 0)}</p>' for v in (0, 200, 400, 600, 800) if cx0[2] <= (v - fmu[1]) / fsd[1] <= cx0[3]))
slide("ml-iforest", "",
      '<div class="vz-split">\n<div class="vz-info"><h2 class="title rise">Isolation Forest:<br><span class="hl">quantos cortes?</span></h2>\n'
      '<p class="a9-it rise" style="--i:1">Como achar alguém numa sala passando paredes ao acaso: quem está sozinho num canto sai em <b>poucos cortes</b>; quem está no meio da multidão, em muitos.</p>\n'
      f'<div class="r8-gd rise" style="--i:2;height:250px">{ftx}</div>\n'
      '<div class="lg lg-neu a10-lgb rise" style="--i:3"><p class="lg-k">LEGENDA</p><p class="lg-i"><b>Isolation Forest</b> = floresta de isolamento</p><p class="lg-i"><b>corte</b> = coluna e valor sorteados ao acaso</p><p class="lg-i"><b>profundidade</b> = cortes até o pedido ficar sozinho</p></div>\n</div>\n'
      f'<div class="vz-chart r8-chart rise" style="--i:2">\n{svg(760, 792, f"{len(FP)} pedidos: o pedido estranho em ciano e um pedido comum em azul", fbase)}{fcam}\n'
      '<p class="vz-cap" style="left:96px;top:22px;width:420px">VALOR DO PEDIDO (R$)</p>\n'
      f'<p class="vz-cap" style="left:330px;top:744px;width:420px;text-align:right">ITENS NO CARRINHO</p>\n{fticks}\n</div>\n</div>\n' + FOOT,
      f"O Isolation Forest, floresta de isolamento, em linguagem de criança: imagine achar uma pessoa numa sala passando paredes ao acaso. "
      f"Quem está sozinho num canto fica isolado em poucas paredes; quem está no meio da multidão precisa de muitas. O gráfico tem "
      f"{len(FP)} pedidos reais, com itens e valor; o ciano é o pedido {J['pedido_id']}, o da combinação estranha, e o azul é um pedido "
      f"comum, com {int(FR[inn][0])} itens e R$ {br(FR[inn][1], 2)}. Cada clique é uma etapa de uma árvore. Etapa 1: a árvore sorteia uma "
      f"coluna e um valor de corte entre o mínimo e o máximo. Etapa 2: o primeiro corte; fica só o lado do pedido estranho, com "
      f"{ca_[0]['restam']} pedidos. Etapa 3: o segundo corte, e ele está sozinho: profundidade 2. Etapa 4: agora o pedido comum, com outro "
      f"sorteio; depois de 4 cortes ainda restam {cn_[3]['restam']} pedidos na caixa. Etapa 5: só no oitavo corte ele fica sozinho. Uma "
      f"árvore só pode ter sorte ou azar; por isso a floresta tem muitas árvores, e o que vale é a média da profundidade. É o próximo slide.")

# ================================================================== 16. Isolation Forest: a média converge
NA = IF["arvores"]
MA, MN = IF["media_anomalo"], IF["media_normal"]
nf = len(FP)
c_n = 2 * (math.log(nf - 1) + 0.5772156649) - 2 * (nf - 1) / nf
sc_a, sc_n = 2 ** (-MA[-1] / c_n), 2 ** (-MN[-1] / c_n)
mx_ = lin(0, len(NA) - 1, 0, 0, 150, 690)
my_ = lin(0, 12, 0, 0, 690, 110)
mbase = (f'<path d="M100 80 V700 H730" fill="none" stroke="{TI}" stroke-width="3"/>'
         + "".join(f'<path d="M100 {my_(v):.1f} H720" stroke="{TN}" stroke-width="2"/>' for v in (3, 6, 9, 12)))
mcam, mtx = "", ""
OBS = ["Uma árvore só: pode ser sorte ou azar", "Com duas, a média já mexe", "A diferença aparece", "Os valores se acomodam", "Cada vez muda menos",
       "Quase parado", "Quase parado", "Convergiu: mais árvores não mudam a média"]


def linha_m(M, e, cor):
    if not e:
        return ""
    return f'<path d="M{" L".join(f"{mx_(i):.1f} {my_(v):.1f}" for i, v in enumerate(M[:e + 1]))}" fill="none" stroke="{cor}" stroke-width="5"/>'


for e in range(len(NA)):
    kind, idx = fx(e, len(NA))
    corpo = (linha_m(MN, e, AZ) + linha_m(MA, e, B6)
             + pontos([(mx_(i), my_(v)) for i, v in enumerate(MN[:e + 1])], AZ, r=7)
             + f'<path d="{"".join(forma("circ", mx_(i), my_(v), 8) for i, v in enumerate(MA[:e + 1]))}" fill="{CI}" stroke="{B6}" stroke-width="3"/>'
             + anel(mx_(e), my_(MA[e]), 20, B6, 3) + anel(mx_(e), my_(MN[e]), 20, AZ, 3))
    mcam += svg(760, 792, f"Etapa {e + 1} de {len(NA)}: médias com {NA[e]} árvores", corpo, cls=f"{kind} fragment", extra=f' data-fragment-index="{idx}"')
    fim = e == len(NA) - 1
    mtx += (f'<div class="r8-etx {kind} fragment" data-fragment-index="{idx}" style="width:840px"><p class="r8-k">ETAPA {e + 1} DE {len(NA)}</p>'
            f'<p class="r8-big">{NA[e]} árvore{"s" if NA[e] > 1 else ""}</p>'
            f'<p class="r8-v">estranho: {br(MA[e], 2)} cortes em média</p><p class="r8-v">comum: {br(MN[e], 2)} cortes em média</p>'
            + (f'<p class="r8-v">score: {br(sc_a, 2)} contra {br(sc_n, 2)}</p>' if fim else "")
            + f'<p class="r8-s">{OBS[e]}</p></div>')
slide("ml-iforest-media", "",
      '<div class="vz-split">\n<div class="vz-info"><h2 class="title rise">Muitas árvores:<br><span class="hl">a média converge</span></h2>\n'
      f'<p class="a9-it rise" style="--i:1">Cada árvore sorteia cortes diferentes. A média de cortes, árvore após árvore, para de mudar: o estranho fica perto de <b>{br(MA[-1], 1)}</b>, o comum perto de <b>{br(MN[-1], 1)}</b>.</p>\n'
      f'<div class="r8-gd rise" style="--i:2;height:250px">{mtx}</div>\n'
      f'<div class="lg lg-neu a10-lgb rise" style="--i:3"><p class="lg-k">LEGENDA</p><p class="lg-i"><b>score</b> = 2^(−média ÷ c): perto de 1 é anômalo</p>'
      f'<p class="lg-i"><b>c</b> = {br(c_n, 2)}: profundidade esperada com {nf} pedidos</p><p class="lg-i"><b>n_estimators</b> = número de árvores (100 e 300)</p></div>\n</div>\n'
      f'<div class="vz-chart r8-chart rise" style="--i:2">\n{svg(760, 792, "Média de cortes por número de árvores", mbase)}{mcam}\n'
      '<p class="vz-cap" style="left:116px;top:22px;width:460px">CORTES ATÉ ISOLAR (MÉDIA)</p>\n'
      '<p class="vz-cap" style="left:330px;top:744px;width:420px;text-align:right">NÚMERO DE ÁRVORES</p>\n'
      + "".join(f'<p class="r8-ax" style="left:{mx_(i) - 30:.0f}px;top:708px;width:60px;text-align:center">{n}</p>' for i, n in enumerate(NA))
      + "".join(f'<p class="r8-ax" style="left:20px;top:{my_(v) - 15:.0f}px;width:64px;text-align:right">{v}</p>' for v in (0, 3, 6, 9, 12))
      + f'<p class="a10-tag fx-in fragment" data-fragment-index="{len(NA) - 1}" style="left:{mx_(len(NA) - 1) - 150:.0f}px;top:{my_(MN[-1]) - 76:.0f}px">comum</p>'
      + f'<p class="a10-tag a10-tag-c fx-in fragment" data-fragment-index="{len(NA) - 1}" style="left:{mx_(len(NA) - 1) - 170:.0f}px;top:{my_(MA[-1]) + 34:.0f}px">estranho</p>\n</div>\n</div>\n' + FOOT,
      f"Uma árvore só pode ter sorte ou azar nos sorteios. Por isso a floresta tem muitas árvores, e o que vale é a média de cortes. Cada "
      f"clique acrescenta árvores, com os mesmos {nf} pedidos do slide anterior, e mostra a média de cortes até isolar o pedido estranho, "
      f"em ciano, e o pedido comum, em azul. "
      + " ".join(f"Com {n} árvore{'s' if n > 1 else ''}: {br(a, 2)} contra {br(b, 2)}." for n, a, b in zip(NA, MA, MN))
      + f" A partir de umas 25 árvores, as médias quase não mudam: convergiu. O Isolation Forest transforma a média num score: 2 elevado "
        f"a menos a média dividida por c, em que c = {br(c_n, 2)} é a profundidade média esperada numa árvore com {nf} pedidos. O estranho "
        f"fica com {br(sc_a, 2)}, perto de 1; o comum, com {br(sc_n, 2)}, abaixo de 0,5. No notebook, o n_estimators, o número de árvores, "
        f"é testado com 100 e 300.")

# ================================================================== 17. LOF
LO = R["lof"]
LP = np.array(LO["pontos"])
la_, lb_ = LO["a"], LO["b"]
esc = 600 / (LP[:, 0].max() - LP[:, 0].min() + 0.6)
lxm, lym = LP[:, 0].min(), (LP[:, 1].max() + LP[:, 1].min()) / 2
lx_ = lambda v: 100 + esc * (v - lxm + 0.3)
ly_ = lambda v: 410 + esc * (lym - v)
lbase = (pontos([(lx_(a), ly_(b)) for k, (a, b) in enumerate(LP) if k not in (la_, lb_)], CZ, r=8, op=0.85)
         + f'<path d="{forma("circ", lx_(LP[lb_][0]), ly_(LP[lb_][1]), 12)}" fill="{AZ}" stroke="{TI}" stroke-width="3"/>'
         + f'<path d="{forma("circ", lx_(LP[la_][0]), ly_(LP[la_][1]), 12)}" fill="{CI}" stroke="{B6}" stroke-width="4"/>')


def vizinhos(alvo, viz, cor, dist):
    x, y = lx_(LP[alvo][0]), ly_(LP[alvo][1])
    d = "".join(f"M{x:.1f} {y:.1f}L{lx_(LP[j][0]):.1f} {ly_(LP[j][1]):.1f}" for j in viz)
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{esc * dist:.1f}" fill="{CI}" fill-opacity="0.1" stroke="{cor}" stroke-width="3" stroke-dasharray="8 6"/>'
            f'<path d="{d}" stroke="{cor}" stroke-width="4"/>' + anel(x, y, 24, cor, 3))


ll1 = svg(760, 792, "Os 5 vizinhos mais perto do ponto A, ligados por linhas", vizinhos(la_, LO["viz_a"], B6, LO["dist_a"]), cls="fx-in fragment", extra=' data-fragment-index="1"')
ll2 = svg(760, 792, "Os 5 vizinhos mais perto do ponto B, ligados por linhas", vizinhos(lb_, LO["viz_b"], AZ, LO["dist_b"]), cls="fx-in fragment", extra=' data-fragment-index="2"')
lofA, lofB = LO["lof"][la_], LO["lof"][lb_]
LT = [("O bairro de cada um", ["A: perto do grupo apertado, mas fora dele", "B: no meio do grupo espalhado"], "Quem é mais estranho? Olhe os vizinhos."),
      (f"A: LOF = {br(lofA, 2)}", [f"até os seus 5 vizinhos: {br(LO['dist_a'], 2)}", f"os vizinhos entre si: {br(LO['dist_viz_a'], 2)}"], "Bairro apertado, A afastado: anômalo."),
      (f"B: LOF = {br(lofB, 2)}", [f"até os seus 5 vizinhos: {br(LO['dist_b'], 2)}, mais que A", f"os vizinhos entre si: {br(LO['dist_viz_b'], 2)}"], "Bairro espalhado, B igual a eles: normal.")]
ltx = ""
for e, (big, vs, s) in enumerate(LT):
    kind, idx = fx(e, 3)
    ltx += (f'<div class="r8-etx {kind} fragment" data-fragment-index="{idx}" style="width:840px"><p class="r8-k">PASSO {e + 1} DE 3</p><p class="r8-big">{big}</p>'
            + "".join(f'<p class="r8-v">{v}</p>' for v in vs) + f'<p class="r8-s">{s}</p></div>')
slide("ml-lof", "",
      '<div class="vz-split">\n<div class="vz-info"><h2 class="title rise">LOF:<br><span class="hl">e os seus vizinhos?</span></h2>\n'
      '<p class="a9-it rise" style="--i:1">Estar longe não basta. O LOF compara a distância de um ponto até os vizinhos com a dos vizinhos entre si. Não é iterativo: é <b>uma conta por ponto</b>.</p>\n'
      f'<div class="r8-gd rise" style="--i:2;height:250px">{ltx}</div>\n'
      '<div class="lg lg-neu a10-lgb rise" style="--i:3"><p class="lg-k">LEGENDA</p><p class="lg-i"><b>LOF</b> (<i>Local Outlier Factor</i>) = fator de anomalia local</p>'
      '<p class="lg-i"><b>k</b> = 5 vizinhos mais perto (o <i>n_neighbors</i>)</p><p class="lg-i"><b>LOF ≈ 1</b>: tão denso quanto os vizinhos</p><p class="lg-i"><b>LOF bem acima de 1</b>: isolado</p></div>\n</div>\n'
      f'<div class="vz-chart r8-chart rise" style="--i:2">\n{svg(760, 792, "Exemplo inventado: um grupo apertado à esquerda, um grupo espalhado à direita, o ponto A em ciano e o ponto B em azul", lbase)}{ll1}{ll2}\n'
      '<p class="vz-cap" style="left:32px;top:22px;width:600px">EXEMPLO INVENTADO, EM 2 DIMENSÕES</p>\n'
      f'<p class="a10-tag" style="left:{lx_(LP[la_][0]) - 20:.0f}px;top:{ly_(LP[la_][1]) - 80:.0f}px">A</p>'
      f'<p class="a10-tag" style="left:{lx_(LP[lb_][0]) - 20:.0f}px;top:{ly_(LP[lb_][1]) - 80:.0f}px">B</p>\n</div>\n</div>\n' + FOOT,
      f"O LOF, Local Outlier Factor, fator de anomalia local. A ideia: estar longe dos outros não basta; o que importa é estar mais longe do "
      f"que os vizinhos costumam estar. O exemplo é inventado, em duas dimensões, para dar para ver: à esquerda, um grupo apertado; à "
      f"direita, um grupo espalhado. O ponto A, em ciano, fica perto do grupo apertado, mas fora dele; o ponto B, em azul, está no meio do "
      f"grupo espalhado. Primeiro clique: os 5 vizinhos mais perto de A. A distância média de A até eles é {br(LO['dist_a'], 2)}, mas "
      f"esses vizinhos ficam a só {br(LO['dist_viz_a'], 2)} dos vizinhos deles: o bairro é apertado e A está afastado. O LOF de A é "
      f"{br(lofA, 2)}. Segundo clique: B está ainda mais longe dos seus vizinhos, {br(LO['dist_b'], 2)}, mas o bairro dele é espalhado, e "
      f"os vizinhos ficam a {br(LO['dist_viz_b'], 2)} uns dos outros. O LOF de B é {br(lofB, 2)}: igual aos vizinhos, normal. A conta "
      f"exata usa a densidade de alcance, mas a ideia é essa razão. O LOF não é iterativo: não há etapas até convergir, é uma conta para "
      f"cada ponto. No notebook, o melhor k foi 35 vizinhos, com distância Manhattan.")

# ================================================================== 18. One-Class SVM
OC = R["ocsvm"]
SP = np.array(OC["pontos"])
NUS = ["0.02", "0.05", "0.2"]
GXX, GYY = np.meshgrid(np.linspace(-2.2, 4.2, 140), np.linspace(-2.2, 4.8, 150))
ox_ = lin(-2.2, 4.2, 0, 0, 100, 710)
oy_ = lin(-2.2, 4.8, 0, 0, 700, 80)
dentro_g = (SP[:, 0] <= 4.2) & (SP[:, 1] <= 4.8)
obase = (f'<path d="M90 60 V700 H730" fill="none" stroke="{TI}" stroke-width="3"/>'
         + pontos([(ox_(a), oy_(b)) for a, b in SP[dentro_g]], CZ, r=5, op=0.8))
ocam, otx = "", ""
for e, nu in enumerate(NUS):
    # o json guarda os pontos arredondados: refaz o ajuste com eles para a cerca e os pontos fora baterem
    m = OneClassSVM(kernel="rbf", nu=float(nu), gamma="scale").fit(SP)
    out = m.predict(SP) == -1
    zz = m.decision_function(np.c_[GXX.ravel(), GYY.ravel()]).reshape(GXX.shape)
    OC["nu"][nu].update(fora=int(out.sum()), vetores=int(len(m.support_)), curvas=contorno(GXX, GYY, zz))
    curvas = "".join("M" + " L".join(f"{ox_(a):.1f} {oy_(b):.1f}" for a, b in c) for c in OC["nu"][nu]["curvas"])
    corpo = (f'<path d="{curvas}" fill="{CI}" fill-opacity="0.12" stroke="{B6}" stroke-width="4"/>'
             + f'<path d="{"".join(forma("circ", ox_(min(a, 4.1)), oy_(min(b, 4.7)), 8) for a, b in SP[out])}" fill="{CI}" stroke="{B6}" stroke-width="2.5"/>')
    kind, idx = fx(e, 3)
    ocam += svg(760, 792, f"Fronteira com nu = {nu.replace('.', ',')}: {OC['nu'][nu]['fora']} pedidos fora", corpo, cls=f"{kind} fragment", extra=f' data-fragment-index="{idx}"')
    otx += (f'<div class="r8-etx {kind} fragment" data-fragment-index="{idx}" style="width:840px"><p class="r8-k">PASSO {e + 1} DE 3</p><p class="r8-big">ν = {br(float(nu), 2)}</p>'
            f'<p class="r8-v">{OC["nu"][nu]["fora"]} de {len(SP)} pedidos fora ({br(OC["nu"][nu]["fora"] / len(SP) * 100, 1)}%)</p>'
            f'<p class="r8-v">{OC["nu"][nu]["vetores"]} vetores de suporte seguram a cerca</p>'
            f'<p class="r8-s">{["Cerca folgada: só os mais distantes ficam fora.", "O ν que o notebook escolheu.", "Cerca apertada: alarme demais."][e]}</p></div>')
oticks = ("".join(f'<p class="r8-ax" style="left:{ox_((v - OC["media"][0]) / OC["desvio"][0]) - 30:.0f}px;top:708px;width:60px;text-align:center">{v}</p>' for v in (0, 25, 50, 75, 100))
          + "".join(f'<p class="r8-ax" style="left:0px;top:{oy_((v - OC["media"][1]) / OC["desvio"][1]) - 15:.0f}px;width:80px;text-align:right">{br(v, 0)}</p>' for v in (0, 250, 500, 750, 1000)))
slide("ml-ocsvm", "",
      '<div class="vz-split">\n<div class="vz-info"><h2 class="title rise">One-Class SVM:<br><span class="hl">uma cerca curva</span></h2>\n'
      '<p class="a9-it rise" style="--i:1">Uma cerca em volta do normal, que pode fazer curva. Os <b>vetores de suporte</b> são os pedidos que seguram a cerca.</p>\n'
      f'<div class="r8-gd rise" style="--i:2;height:250px">{otx}</div>\n'
      '<div class="lg lg-neu a10-lgb rise" style="--i:3"><p class="lg-k">LEGENDA</p><p class="lg-i"><b>SVM</b> = máquina de vetores de suporte</p><p class="lg-i"><b>RBF</b> = função de base radial · <b>γ</b> (gama) = curva</p><p class="lg-i">em inglês: <i>Support Vector Machine</i>, <i>Radial Basis Function</i></p><p class="lg-i"><b>ν</b> (nu) = fração máxima de pedidos fora da cerca</p></div>\n</div>\n'
      f'<div class="vz-chart r8-chart rise" style="--i:2">\n{svg(760, 792, f"{len(SP)} pedidos por itens e valor", obase)}{ocam}\n'
      '<p class="vz-cap" style="left:106px;top:22px;width:420px">VALOR DO PEDIDO (R$)</p>\n'
      f'<p class="vz-cap" style="left:330px;top:744px;width:420px;text-align:right">ITENS NO CARRINHO</p>\n{oticks}\n</div>\n</div>\n' + FOOT,
      f"O One-Class SVM, uma variação da SVM, Support Vector Machine, máquina de vetores de suporte, que aprende só com uma classe, o "
      f"normal. Ele desenha uma cerca em volta dos dados; com o kernel RBF, Radial Basis Function, função de base radial, a cerca pode "
      f"fazer curvas, e o γ, gama, controla o quanto ela dobra. Os pedidos que encostam na cerca e a seguram são os vetores de suporte. O "
      f"gráfico tem {len(SP)} pedidos, com itens e valor. O ν, a letra grega nu, diz que fração dos pedidos pode ficar de fora, e na prática "
      f"fica perto disso. Cada clique muda o ν. Com 0,02: {OC['nu']['0.02']['fora']} pedidos fora, {br(OC['nu']['0.02']['fora'] / len(SP) * 100, 1)}%. "
      f"Com 0,05, o valor que o notebook escolheu: {OC['nu']['0.05']['fora']} fora, {br(OC['nu']['0.05']['fora'] / len(SP) * 100, 1)}%. Com 0,2: "
      f"{OC['nu']['0.2']['fora']} fora, {br(OC['nu']['0.2']['fora'] / len(SP) * 100, 1)}%: a cerca fica apertada e gera alarme demais. O ν "
      f"faz o papel da contaminação dos outros detectores. O método não é iterativo para a turma ver: ele resolve uma otimização de uma vez.")

# ================================================================== 19. Autoencoder
AE = R["autoencoder"]
NOMES_AE = ["itens", "valor", "desconto", "distância", "sessão", "tentativas", "idade da conta", "hora (seno)", "hora (cosseno)"]


def rede():
    xs = [90, 420, 750]
    ns = [14, 8, 14]
    ys = [[30 + (160 * j / (n - 1)) for j in range(n)] for n in ns]
    d = "".join(f"M{xs[c]} {y0:.1f}L{xs[c + 1]} {y1:.1f}" for c in range(2) for y0 in ys[c] for y1 in ys[c + 1])
    corpo = f'<path d="{d}" stroke="{TN}" stroke-width="1.2"/>'
    for c in range(3):
        corpo += f'<path d="{"".join(forma("circ", xs[c], y, 7) for y in ys[c])}" fill="{AZ if c != 1 else B6}"/>'
    for k, y in enumerate((60, 110, 160)):
        corpo += (f'<g opacity="0"><path d="{forma("circ", 90, y, 8)}" fill="{CI}" stroke="{B6}" stroke-width="2"/>'
                  f'<animateTransform attributeName="transform" type="translate" values="0 0;330 {110 - y};660 0" dur="3s" begin="{k}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="0;1;1;0" dur="3s" begin="{k}s" repeatCount="indefinite"/></g>')
    return corpo


AX = lin(-10, 10, 0, 0, 10, 490)


def barras_ae(ent, sai):
    corpo = f'<path d="M{AX(0):.1f} 0 V279" stroke="{TI}" stroke-width="2"/>'
    for j, (a, b) in enumerate(zip(ent, sai)):
        y = 31 * j
        for v, dy, cor in ((a, 6, CZ), (b, 17, AZ)):
            x0, x1 = sorted((AX(0), AX(max(-10, min(10, v)))))
            corpo += f'<rect x="{x0:.1f}" y="{y + dy}" width="{max(2, x1 - x0):.1f}" height="9" rx="3" fill="{cor}"/>'
    return corpo


def painel_ae(nome, dados, top, cls_v, extra=""):
    return (f'<div class="a10-aep{extra}" style="top:{top}px"><div class="a10-aeh"><p class="a10-aen">{nome}</p><p class="a10-aev{cls_v}">erro = {br(dados["erro"], 3)}</p></div>'
            f'<div class="a10-ae"><div class="a10-ael">{"".join(f"<p>{n}</p>" for n in NOMES_AE)}</div>'
            + svg(500, 279, f"Entrada e saída da rede para cada coluna do pedido {dados['pedido_id']}", barras_ae(dados["entrada"], dados["saida"]), style="display:block;width:500px;height:279px")
            + '</div></div>')


razao = AE["suspeito"]["erro"] / AE["normal"]["erro"]
slide("ml-autoencoder", "",
      '<div class="vz-split">\n<div class="vz-info"><h2 class="title rise">Autoencoder:<br><span class="hl">copiar o normal</span></h2>\n'
      '<p class="a9-it rise" style="--i:1">Uma rede aprende a <b>copiar</b> o pedido por um gargalo. O estranho sai torto, e o tamanho do erro é o score.</p>\n'
      f'<div class="a10-cv rise" style="--i:2;width:840px;height:200px">{svg(840, 200, "Rede com 14 entradas, 8 neurônios no meio e 14 saídas; pontos ciano atravessam a rede", rede())}'
      '<p class="a10-lab" style="left:10px;top:-14px">ENTRADA · 14</p><p class="a10-lab" style="left:345px;top:-14px">GARGALO · 8</p><p class="a10-lab" style="left:670px;top:-14px">SAÍDA · 14</p></div>\n'
      f'<div class="a10-nums rise" style="--i:3"><div class="r8-num"><p class="r8-nb">{br(AE["normal"]["erro"], 3)}</p><p class="r8-nt">erro de um pedido comum</p></div>'
      f'<div class="r8-num fx-in fragment" data-fragment-index="1"><p class="r8-nb">{br(AE["suspeito"]["erro"], 2)}</p><p class="r8-nt">erro do {AE["suspeito"]["pedido_id"]}: {br(razao, 0)} vezes mais</p></div></div>\n'
      f'<div class="lg lg-neu a10-lgb rise" style="--i:4"><p class="lg-i"><b>MLP</b> = perceptron multicamadas: a rede</p><p class="lg-i">em inglês: <i>Multi-Layer Perceptron</i></p>'
      f'<p class="lg-i"><b>erro</b> = média de (entrada − saída)² · <b>limiar</b> = {br(AE["limiar"], 2)}</p></div>\n</div>\n'
      '<div class="vz-chart r8-chart rise" style="--i:2">\n'
      + painel_ae(f"Pedido comum {AE['normal']['pedido_id']}", AE["normal"], 24, "")
      + painel_ae(f"Pedido {AE['suspeito']['pedido_id']}", AE["suspeito"], 380, " a10-aev-c", extra=' fx-in fragment" data-fragment-index="1')
      + f'<div class="a10-key" style="position:absolute;left:32px;top:736px"><p><span class="a10-sw" style="background:{CZ}"></span>entrada (padronizada)</p><p><span class="a10-sw" style="background:{AZ}"></span>saída da rede</p></div>\n'
      '</div>\n</div>\n' + FOOT,
      f"O Autoencoder, a ideia mais curiosa. Uma rede neural, o MLP, Multi-Layer Perceptron, perceptron multicamadas, é treinada para "
      f"devolver na saída o mesmo pedido que recebeu na entrada. O truque é o gargalo: 14 números entram (as colunas padronizadas e o "
      f"one-hot do canal e do pagamento), mas o meio da rede tem só 8 neurônios, então ela precisa aprender o padrão dos pedidos para "
      f"reconstruí-los. Como quase todo pedido é normal, ela aprende a copiar bem o normal. À direita, as barras cinza são a entrada e as "
      f"azuis, a saída da rede, coluna por coluna. O pedido comum {AE['normal']['pedido_id']} sai quase igual: o erro de reconstrução, a "
      f"média das diferenças ao quadrado, é {br(AE['normal']['erro'], 3)}. No clique, o pedido {AE['suspeito']['pedido_id']}: valor, "
      f"distância e tentativas muito acima do normal, e a rede não consegue copiar; ela puxa a saída de volta para o que conhece. O erro é "
      f"{br(AE['suspeito']['erro'], 2)}, {br(razao, 0)} vezes o do pedido comum. O limiar, o erro dos 5% piores no treino, é "
      f"{br(AE['limiar'], 2)}. O treino da rede é iterativo, mas o score não: é uma conta por pedido. No notebook, a melhor rede usou 8 "
      f"neurônios no meio, ativação tanh e alpha de 0,01.")

# ================================================================== 20. comparar os detectores
CMP = [("Z-Score", "uma coluna", "Quantos desvios da média?", "não"),
       ("IQR (Tukey)", "uma coluna", "Passou da cerca dos quartis?", "não"),
       ("Elliptic Envelope", "todas juntas", "Está fora da elipse do normal?", "sim: elipse"),
       ("Isolation Forest", "todas juntas", "Fica sozinho com poucos cortes?", "sim"),
       ("LOF", "os vizinhos", "Mais isolado que os vizinhos?", "sim"),
       ("One-Class SVM", "todas juntas", "Está fora da cerca curva?", "sim"),
       ("Autoencoder", "todas juntas", "A rede copia mal?", "sim")]


def tag(v):
    return f'<p class="{"a9-yes" if v.startswith("sim") else "a9-no"}">{v}</p>'


linhas = "".join(f'<div class="a10-crow fx-in fragment" data-fragment-index="{1 if i < 2 else 2}"><p class="r8-tm">{m}</p><p class="a9-qt">{a}</p><p class="a9-qt">{b}</p>{tag(c)}</div>'
                 for i, (m, a, b, c) in enumerate(CMP))
slide("ml-comparar", "neu",
      '<div class="es-toprow"><h2 class="title rise">Sete detectores,<br><span class="hl">sete perguntas</span></h2><p class="es-lead-r rise" style="--i:1">Todos dão um score sem precisar de rótulo. A diferença é o que cada um olha, e se ele enxerga a <b>combinação</b> das colunas.</p></div>\n'
      '<div class="r8-card a9-tcard rise" style="--i:2"><div class="a10-crow r8-thead"><p class="r8-th">DETECTOR</p><p class="r8-th">OLHA</p><p class="r8-th">A PERGUNTA</p><p class="r8-th">VÊ COMBINAÇÕES?</p></div>'
      + linhas + '</div>\n'
      '<p class="r8-insight fx-in fragment" data-fragment-index="3"><b>Qual é o melhor?</b> Sem rótulo, não dá para saber de olho. A parte prática mede todos na mesma base.</p>\n'
      + FOOT,
      "Os sete detectores da aula lado a lado. O primeiro clique mostra os estatísticos: o Z-Score pergunta quantos desvios o valor está da "
      "média, e o IQR, se o valor passou da cerca dos quartis. Os dois olham uma coluna por vez e não veem combinações. O segundo clique "
      "mostra os de aprendizado de máquina, que olham as colunas juntas: o Elliptic Envelope pergunta se o pedido está fora da elipse do "
      "normal, e por isso supõe que o normal tem forma de elipse; o Isolation Forest, se o pedido fica sozinho com poucos cortes; o LOF, se "
      "ele está mais isolado que os vizinhos; o One-Class SVM, se ele está fora de uma cerca curva; e o Autoencoder, se a rede copia mal o "
      "pedido. No último clique, a pergunta que abre a parte prática: qual é o melhor? Sem rótulo, não dá para saber de olho. O notebook "
      "mede todos na mesma base, com um truque: fabricar anomalias.")

# ================================================================== 21. divisória 04
ORD_ROC = sorted(R["resultados"], key=lambda r: -r["roc_auc"])
NOME3D = {"Elliptic Envelope": "Elliptic", "Local Outlier Factor (LOF)": "LOF", "Autoencoder": "Autoenc.", "One-Class SVM": "OC-SVM",
          "IQR (Tukey)": "IQR", "Isolation Forest": "I. Forest", "Z-Score": "Z-Score"}
divisor("sec-pratica", "04", "Detecção na prática", "Sem rótulo, como medir? Fabricando anomalias",
        cenas.barras3d([r["roc_auc"] for r in ORD_ROC], [NOME3D[r["modelo"]] for r in ORD_ROC], [r["modelo"] for r in ORD_ROC].index(VENC),
                       "ROC-AUC de cada detector", "média de 10 rodadas; o Elliptic Envelope na frente"),
        "Início da parte prática. As colunas em 3D são o ROC-AUC de cada detector na base da aula, a média de 10 rodadas: "
        + ", ".join(f"{CURTO[r['modelo']]} com {br(r['roc_auc'], 3)}" for r in ORD_ROC)
        + ". A coluna ciano é o vencedor, o Elliptic Envelope. Agora o caminho do notebook: preparar, fabricar anomalias para ter o que "
          "medir, comparar os sete detectores e usar o vencedor em pedidos novos.", still=3)

# ================================================================== 22. fluxo
FLX = [("Obtenção", "O que tem na base?", ["pd.read_csv", "isna().sum()", "describe()", "outliers pelo IQR"]),
       ("Preparação", "Tudo na mesma régua?", ["hora: seno e cosseno", "SimpleImputer", "OneHotEncoder", "StandardScaler"]),
       ("Anomalias sintéticas", "Como medir sem rótulo?", ["contextuais", "extremas", "y = 1 só nas fabricadas"]),
       ("Avaliação", "Qual detector acha mais?", ["GridSearchCV", "cross_validate", "ROC-AUC", "Average Precision"]),
       ("Uso", "E um pedido novo?", ["joblib.dump", "joblib.load", "score_samples", "predict"])]
slide("pr-fluxo", "neu",
      '<div class="es-toprow"><h2 class="title rise">O caminho<br><span class="hl">do notebook</span></h2><p class="es-lead-r rise" style="--i:1">Cada etapa responde uma pergunta. O <b>Pipeline</b> junta o pré-processamento e o detector numa peça só.</p></div>\n'
      '<div class="r8-steps">' + "".join(
          f'<div class="rise" style="--i:{i + 2}"><div class="r8-step fx-hi fragment" data-fragment-index="{i + 1}"><div class="c2-badge r8-badge"><p>{i + 1}</p></div><div class="r8-sh"><h3 class="r8-st">{t}</h3><p class="r8-sq">{q}</p></div><div class="r8-chips">'
          + "".join(f'<p class="r8-code">{c}</p>' for c in cs) + "</div></div></div>" for i, (t, q, cs) in enumerate(FLX)) + '</div>\n' + FOOT,
      "O caminho do notebook. Cada clique destaca uma etapa. 1, obtenção: ler o arquivo, contar as lacunas, resumir as colunas e achar os "
      "outliers de cada coluna pelo IQR. 2, preparação: a hora vira seno e cosseno; as lacunas viram a mediana ou a categoria mais comum, "
      "com o SimpleImputer; o canal e a forma de pagamento viram colunas de 0 e 1, com o OneHotEncoder; e tudo fica na mesma escala, com o "
      "StandardScaler. Diferente da aula 09, não há capping: cortar os extremos apagaria justamente as anomalias. 3, anomalias sintéticas: "
      "como não há rótulo, o notebook fabrica pedidos estranhos, contextuais e extremos, e só eles recebem y = 1. 4, avaliação: cada "
      "detector testa uma grade de parâmetros com o GridSearchCV, e o cross_validate mede o ROC-AUC e a Average Precision em 10 rodadas. 5, "
      "uso: o vencedor é salvo com joblib e dá o score e a marcação de pedidos novos.")

# ================================================================== 23. anomalias sintéticas
SN = R["sinteticas"]
exc, exe = SN["ex_contextual"], SN["ex_extrema"]
cores3 = [AZ, B6, CZ]
src = [0, 2, 1, 0, 1, 2, 2, 0, 1]
fr = "".join(f'<rect x="{20 + 74 * j}" y="{14 + 40 * r_}" width="66" height="30" rx="6" fill="{cores3[r_]}" fill-opacity="0.9"/>' for r_ in range(3) for j in range(9))
fr += f'<rect x="12" y="138" width="680" height="46" rx="12" fill="none" stroke="{CI}" stroke-width="4"/>'
for j in range(9):
    dy = 14 + 40 * src[j] - 146
    fr += (f'<g><rect x="{20 + 74 * j}" y="146" width="66" height="30" rx="6" fill="{cores3[src[j]]}"/>'
           f'<animateTransform attributeName="transform" type="translate" values="0 {dy};0 {dy};0 0;0 0;0 0;0 {dy}" dur="7s" begin="{0.15 * j:.2f}s" repeatCount="indefinite"/></g>')
mx_e = lin(0, 6000, 0, 0, 20, 680)
mxr = SN["max_real"]["valor_total"]
ext = (f'<rect x="20" y="40" width="{mx_e(mxr) - 20:.1f}" height="36" rx="8" fill="{AZ}"/>'
       f'<rect x="20" y="112" width="{mx_e(mxr) - 20:.1f}" height="36" rx="8" fill="{CZ}"/>'
       f'<rect x="{mx_e(mxr):.1f}" y="112" width="{mx_e(exe["valor_total"]) - mx_e(mxr):.1f}" height="36" rx="6" fill="{CI}" stroke="{B6}" stroke-width="3">'
       f'<animate attributeName="opacity" values="0.3;1;0.3" dur="2s" repeatCount="indefinite"/></rect>'
       f'<path d="M{mx_e(mxr):.1f} 20 V170" stroke="{TI}" stroke-width="3" stroke-dasharray="8 6"/>')
slide("pr-sinteticas", "neu",
      f'<div class="es-toprow"><h2 class="title rise">Sem rótulo?<br><span class="hl">Fabrique anomalias</span></h2><p class="es-lead-r rise" style="--i:1">Para dar nota aos detectores, o notebook mistura <b>{SN["n"]}</b> pedidos fabricados aos {br(R["n"], 0)} reais. O bom detector põe os fabricados no alto da lista.</p></div>\n'
      '<div class="r8-two">\n'
      f'<div class="r8-card rise" style="--i:2"><p class="lp-tag">CONTEXTUAIS · {SN["contextual"]}</p><h3 class="r8-q">Pedido Frankenstein</h3>'
      f'<div class="a10-cv" style="width:704px;height:190px">{svg(704, 190, "Três pedidos reais em faixas de cores; peças de cada um descem e montam um pedido novo com cores misturadas", fr)}</div>'
      f'<p class="r8-t">Cada coluna vem de um pedido real diferente: os valores existem, a <b>combinação</b> não. Ex.: {int(exc["itens"])} itens, R$ {br(exc["valor_total"], 2)}, {br(exc["desconto_pct"], 1)}% de desconto.</p></div>\n'
      f'<div class="r8-card rise" style="--i:3"><p class="lp-tag">EXTREMAS · {SN["extrema"]}</p><h3 class="r8-q">Além do máximo</h3>'
      f'<div class="a10-cv" style="width:704px;height:190px">{svg(704, 190, "A barra do maior valor real e, abaixo, um valor fabricado que passa dela, com a sobra em ciano", ext)}'
      f'<p class="a10-tag" style="left:30px;top:44px">maior real: R$ {br(mxr, 2)}</p><p class="a10-tag" style="left:30px;top:116px">fabricado: R$ {br(exe["valor_total"], 2)}</p></div>'
      f'<p class="r8-t">De 1 a 3 colunas passam do <b>maior valor real</b>, somando de 1 a 3 IQR. Ex.: {int(exe["itens"])} itens por R$ {br(exe["valor_total"], 2)}.</p></div>\n'
      '</div>\n'
      f'<div class="lg-row a9-dzl rise" style="--i:4;grid-template-columns:1fr 1fr;gap:6px 48px;border-left:0"><p class="lg-line"><b>y</b> = 1 nos {SN["n"]} fabricados; 0 nos reais, até nas fraudes escondidas</p><p class="lg-line"><b>contaminação</b> = {SN["n"]} ÷ {br(R["n"] + SN["n"], 0)} ≈ 5%</p>'
      '<p class="lg-line"><b>reamostragem</b> = 10 rodadas, cada uma com 80% dos pedidos</p><p class="lg-line"><b>sintético</b> = fabricado só para a prova</p></div>\n'
      + FOOT,
      f"O truque da parte prática. Sem rótulo, como dar nota a um detector? Fabricando anomalias e vendo se ele as acha. O notebook mistura "
      f"{SN['n']} pedidos fabricados aos {br(R['n'], 0)} reais, cerca de 5% do total, e marca y = 1 só nos fabricados. Os reais ficam com "
      f"y = 0, até as fraudes escondidas, então a nota é aproximada: um detector que acha uma fraude real é contado como alarme falso. Dois "
      f"tipos de anomalia fabricada, metade de cada. Contextuais, {SN['contextual']}: o pedido Frankenstein. Cada coluna vem de um pedido real "
      f"sorteado diferente; na animação, as peças de três pedidos descem e montam um pedido novo. Todos os valores existem na base, mas a "
      f"combinação não: por exemplo, {int(exc['itens'])} itens, R$ {br(exc['valor_total'], 2)} e {br(exc['desconto_pct'], 1)}% de desconto. "
      f"É o tipo difícil, que nenhuma regra de uma coluna acha. Extremas, {SN['extrema']}: de uma a três colunas sorteadas passam do maior "
      f"valor real, somando de 1 a 3 IQR. Por exemplo, {int(exe['itens'])} itens por R$ {br(exe['valor_total'], 2)}, quando o maior valor "
      f"real é R$ {br(mxr, 2)}. Para a nota não depender de um sorteio, a avaliação repete em 10 rodadas, cada uma com 80% dos pedidos, e "
      f"tira a média.")

# ================================================================== 24. as quatro medidas (ELI5, no estilo do km-metricas do deck 09)
MW, MH = 354, 116
FILA = [1, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0]          # 1 = fabricado; da frente (esquerda) para o fim da fila
QX = [22 + 28 * k for k in range(len(FILA))]
QY = 34


def fila(r=9):
    fab = "".join(forma("circ", QX[k], QY, r) for k, f_ in enumerate(FILA) if f_)
    rea = "".join(forma("circ", QX[k], QY, r) for k, f_ in enumerate(FILA) if not f_)
    return (f'<path d="M10 {QY + 20} H344" stroke="{TN}" stroke-width="3"/>'
            f'<path d="{rea}" fill="{CZ}"/><path d="{fab}" fill="{CI}" stroke="{B6}" stroke-width="2.5"/>')


# 1. ROC-AUC: pares (fabricado, real) sorteados; o fabricado costuma estar na frente
pares = [(0, 2), (3, 7), (6, 4), (1, 9)]
vis_roc = fila()
for cor, lado in ((B6, 0), (AZ, 1)):
    xs = [QX[p[lado]] for p in pares]
    vis_roc += (f'<g><circle cx="0" cy="{QY}" r="15" fill="none" stroke="{cor}" stroke-width="4"/>'
                f'<animateTransform attributeName="transform" type="translate" values="{";".join(f"{x} 0" for x in xs + xs[:1])}" dur="8s" repeatCount="indefinite"/></g>')
vis_roc += f'<path d="M330 92 H24 m14 -10 l-14 10 l14 10" fill="none" stroke="{TI}" stroke-width="3"/>'
# 2. Average Precision: o cursor desce a fila; a linha é a precisão até ali
prec = [sum(FILA[:k + 1]) / (k + 1) for k in range(len(FILA))]
vis_ap = (fila()
          + f'<path d="M{" L".join(f"{QX[k]:.1f} {112 - 48 * p:.1f}" for k, p in enumerate(prec))}" fill="none" stroke="{AZ}" stroke-width="4"/>'
          + f'<g><rect x="{QX[0] - 13}" y="14" width="26" height="100" rx="8" fill="{CI}" fill-opacity="0.22" stroke="{B6}" stroke-width="3"/>'
          f'<animateTransform attributeName="transform" type="translate" values="0 0;{QX[-1] - QX[0]} 0" dur="6s" repeatCount="indefinite"/></g>')
# 3. F1: os 4 primeiros são marcados; acertos, alarme falso e o que escapou
corte = 4
vis_f1 = (f'<rect x="8" y="12" width="{QX[corte - 1] + 16 - 8}" height="46" rx="10" fill="{CI}" fill-opacity="0.2" stroke="{B6}" stroke-width="3" stroke-dasharray="8 6">'
          f'<animate attributeName="opacity" values="0.4;1;0.4" dur="2.6s" repeatCount="indefinite"/></rect>' + fila()
          + f'<path d="{"".join(forma("check", QX[k], 86, 8) for k in range(corte) if FILA[k])}" fill="none" stroke="{B6}" stroke-width="4" stroke-linecap="round"/>'
          + f'<path d="{"".join(forma("x", QX[k], 86, 8) for k in range(corte) if not FILA[k])}" stroke="{TI}" stroke-width="4" stroke-linecap="round"/>'
          + f'<path d="{"".join(forma("circ", QX[k], 86, 9) for k in range(corte, len(FILA)) if FILA[k])}" fill="none" stroke="{LA}" stroke-width="4"/>')
# 4. fração marcada: 20 caixas; o EE marca 1 (5%), o IQR marca 9 (47%)
cx4 = [(22 + 31 * j, 18 + 40 * r_) for r_ in range(2) for j in range(10)]
vis_fr = "".join(f'<rect x="{x}" y="{y}" width="26" height="30" rx="6" fill="{TN}"/>' for x, y in cx4)
vis_fr += (f'<g opacity="1"><animate attributeName="opacity" values="1;1;0;0;1" dur="7s" repeatCount="indefinite"/>'
           f'<rect x="{cx4[0][0]}" y="{cx4[0][1]}" width="26" height="30" rx="6" fill="{CI}" stroke="{B6}" stroke-width="3"/></g>'
           f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" dur="7s" repeatCount="indefinite"/>'
           + "".join(f'<rect x="{x}" y="{y}" width="26" height="30" rx="6" fill="{LA}"/>' for x, y in cx4[:9]) + '</g>')
ev = RES[VENC]
MEDIDAS = [
    ("ROC-AUC", "o sorteio de pares", vis_roc, "Na fila, um anel num fabricado e outro num real trocam de par; a seta aponta a frente da fila",
     "Sorteie um fabricado e um real: qual a chance de o fabricado estar <b>mais à frente</b> na fila?",
     "0,5 é cara ou coroa; 1, o fabricado sempre na frente.", f"Elliptic: {br(ev['roc_auc'], 3)}"),
    ("AVERAGE PRECISION", "o começo da fila", vis_ap, "Um cursor desce a fila; a linha azul mostra a fração de fabricados vistos até ali",
     "Descendo a fila, que fração dos revisados era <b>fabricada</b>? A média a cada acerto.",
     "De 0 a 1. O acaso vale 0,05, a fração de fabricados.", f"Elliptic: {br(ev['ap'], 3)}"),
    ("F1", "marcar ou não marcar", vis_f1, "Os quatro primeiros da fila estão marcados: três acertos, um alarme falso e um fabricado que escapou",
     "Só olha a <b>marcação</b>: equilibra os alarmes certos com os fabricados que escaparam.",
     "De 0 a 1. Cai quando marca demais ou de menos.", f"Elliptic: {br(ev['f1'], 3)}"),
    ("FRAÇÃO MARCADA", "o tamanho da revisão", vis_fr, "Vinte caixas: uma marcada em ciano, depois nove marcadas em laranja",
     "Que parte dos pedidos o detector manda alguém <b>revisar</b>?",
     f"Perto da contaminação, 5%. O IQR marcou <b>{br(RES['IQR (Tukey)']['marcados'] * 100, 0)}%</b>.", f"Elliptic: {br(ev['marcados'] * 100, 1)}%"),
]
m_cards = ""
for m_j, (m_nome, m_tag, m_vis, m_lab, m_txt, m_esp, m_val) in enumerate(MEDIDAS):
    m_cards += (f'<div class="a9-mc rise" style="--i:{2 + m_j}"><p class="a9-mn">{m_nome}</p><p class="a9-mtag">{m_tag}</p>'
                f'<div class="a9-mv">{svg(MW, MH, m_lab, m_vis)}</div><p class="a9-mt">{m_txt}</p>'
                f'<div {frag("fx-in a9-me", m_j + 1)}><p class="a9-mel">O QUE ESPERAR</p><p class="a9-met">{m_esp}</p><p class="a9-mev">{m_val}</p></div></div>')
slide("pr-metricas", "neu",
      '<div class="es-toprow"><h2 class="title rise">As medidas<br><span class="hl">sem mistério</span></h2><p class="es-lead-r rise" style="--i:1">O detector põe os pedidos numa <b>fila de revisão</b>, do mais estranho ao mais comum. Os fabricados deveriam estar na frente.</p></div>\n'
      f'<div class="a9-m4">{m_cards}</div>\n'
      '<div class="lg-row a9-dzl rise" style="--i:6;display:flex;flex-wrap:wrap;gap:6px 48px;border-left:0"><p class="lg-line"><b>ROC-AUC</b> (<i>Area Under the ROC Curve</i>) = área sob a curva ROC</p><p class="lg-line"><b>Average Precision</b> (AP) = precisão média</p>'
      '<p class="lg-line"><b>ROC</b> (<i>Receiver Operating Characteristic</i>) = característica de operação do receptor</p><p class="lg-line"><b>F1</b> = média harmônica de precisão e revocação</p></div>\n'
      + FOOT,
      f"As quatro medidas em linguagem de criança. Imagine que o detector organiza os pedidos numa fila de revisão, do mais estranho, na "
      f"frente, ao mais comum, no fim. Os pontos ciano são os pedidos fabricados, que deveriam estar na frente; os cinza, os reais. Os "
      f"desenhos se mexem sozinhos; cada clique revela o que esperar de uma medida e o valor do vencedor. ROC-AUC, Area Under the ROC "
      f"Curve, área sob a curva ROC, de Receiver Operating Characteristic: sorteie um fabricado e um real; o ROC-AUC é a chance de o "
      f"fabricado estar mais à frente. 0,5 é cara ou coroa; 1, sempre na frente. O Elliptic Envelope fez {br(ev['roc_auc'], 3)}. Average "
      f"Precision, precisão média: desça a fila e, a cada fabricado encontrado, anote que fração dos revisados até ali era fabricada; a "
      f"média dessas frações é a AP. Ela valoriza o começo da fila, que é o que a equipe de fato revisa. O acaso vale a fração de "
      f"fabricados, perto de 0,05. O vencedor fez {br(ev['ap'], 3)}. F1: só olha a marcação, os pedidos que o detector manda revisar; é a "
      f"média harmônica da precisão (dos marcados, quantos eram fabricados) e da revocação (dos fabricados, quantos foram marcados). Cai "
      f"tanto quando marca demais quanto de menos. O vencedor fez {br(ev['f1'], 3)}. Fração marcada: que parte dos pedidos vai para "
      f"revisão. Não é nota, é custo: deve ficar perto da contaminação, 5%. O Elliptic Envelope marcou {br(ev['marcados'] * 100, 1)}%; o "
      f"IQR marcou {br(RES['IQR (Tukey)']['marcados'] * 100, 0)}%, e ninguém revisa quase metade dos pedidos.")

# ================================================================== 25. resultados
best = {k: max(r[k] for r in R["resultados"]) for k in ("roc_auc", "ap", "f1")}


def cel(v, k, casas=3):
    return f'<div class="r8-tcell"><p class="r8-tv{" r8-tbest" if abs(v - best[k]) < 1e-9 else ""}">{br(v, casas)}</p></div>'


rrows = ""
for r in ORD_ROC:
    mk = r["marcados"]
    pill = f'<p class="a10-er">{br(mk * 100, 1)}%</p>' if mk > 0.08 else f'<p class="r8-tv">{br(mk * 100, 1)}%</p>'
    rrows += (f'<div class="a10-rrow"><div class="a10-mt"><p class="r8-tm">{CURTO[r["modelo"]]}</p>{"<p class=" + chr(34) + "a10-win" + chr(34) + ">vencedor</p>" if r["modelo"] == VENC else ""}</div>'
              + cel(r["roc_auc"], "roc_auc") + cel(r["ap"], "ap") + cel(r["f1"], "f1")
              + f'<div class="r8-tcell">{pill}</div><div class="r8-tcell"><p class="r8-ts">{br(r["segundos"], 1)} s</p></div></div>')
ae_ = RES["Autoencoder"]
slide("pr-resultados", "neu",
      '<div class="es-toprow"><h2 class="title rise">Sete detectores<br><span class="hl">na mesma prova</span></h2><p class="es-lead-r rise" style="--i:1">Média de 10 rodadas com 80% dos pedidos e os 105 fabricados. Em ciano, o melhor de cada medida.</p></div>\n'
      '<div class="r8-card a9-tcard rise" style="--i:2"><div class="a10-rrow r8-thead"><p class="r8-th">DETECTOR</p><p class="r8-th">ROC-AUC</p><p class="r8-th">AVERAGE PRECISION</p><p class="r8-th">F1</p><p class="r8-th">MARCADOS</p><p class="r8-th">TEMPO</p></div>'
      + rrows + '</div>\n'
      f'<p class="r8-insight a9-dsi fx-in fragment" data-fragment-index="1"><b>Elliptic Envelope: melhor ROC-AUC e F1.</b> Na AP, o Autoencoder fica à frente por {br(ae_["ap"] - ev["ap"], 3)}, {br(ae_["segundos"] / ev["segundos"], 0)}× mais lento.</p>\n'
      + FOOT,
      f"A prova do notebook: os sete detectores, cada um com a sua grade de parâmetros escolhida pela Average Precision no GridSearchCV, "
      f"medidos em 10 rodadas com 80% dos pedidos reais e os {SN['n']} fabricados. A tabela está em ordem de ROC-AUC, e o ciano marca o "
      f"melhor de cada medida. "
      + " ".join(f"{CURTO[r['modelo']]}: ROC-AUC {br(r['roc_auc'], 3)}, AP {br(r['ap'], 3)}, F1 {br(r['f1'], 3)}, marcou {br(r['marcados'] * 100, 1)}%." for r in ORD_ROC)
      + f" Os estatísticos ficam no fim do ROC-AUC e marcam demais: o Z-Score manda {br(RES['Z-Score']['marcados'] * 100, 1)}% para revisão e "
        f"o IQR, {br(RES['IQR (Tukey)']['marcados'] * 100, 1)}%, em laranja. No clique, o veredito: o Elliptic Envelope vence em ROC-AUC e "
        f"F1, com support_fraction de 0,7, isto é, a elipse usa os 70% de pedidos mais compactos. Na Average Precision, o Autoencoder fica "
        f"à frente por pouco, {br(ae_['ap'], 3)} contra {br(ev['ap'], 3)}, uma diferença menor que a variação entre as rodadas, e é "
        f"{br(ae_['segundos'] / ev['segundos'], 0)} vezes mais lento. A elipse funciona bem aqui porque o normal desta base é compacto e a "
        f"fraude é uma combinação fora dele.")

# ================================================================== 26. o vencedor acha o quê?
AU = R["aumentado"]["por_tipo"]
TIPOS = [("extremas fabricadas", AU["extrema"]), ("contextuais fabricadas", AU["contextual"]), ("pedidos reais", AU["real"])]
t_rows = "".join(f'<div class="a10-dr"><p class="a10-dl">{n}</p><div class="a9-dt"><div class="a9-db{" a9-db-c" if j == 0 else ""}" style="width:{max(1.5, 100 * v):.1f}%"></div></div><p class="a10-dv">{br(v * 100, 1)}%</p></div>'
                 for j, (n, v) in enumerate(TIPOS))
REA = sorted(R["reais"], key=lambda r: -r["contestados_top100"])
c_rows = "".join(f'<div class="a10-dr"><p class="a10-dl">{CURTO[r["modelo"]]}</p><div class="a9-dt"><div class="a9-db{" a9-db-c" if r["modelo"] == VENC else ""}" style="width:{100 * r["contestados_top100"] / R["contestados"]:.1f}%"></div></div><p class="a10-dv">{r["contestados_top100"]}</p></div>'
                 for r in REA)
cn_norm = R["contestados"] - fm["contestados_marcados"]
slide("pr-vencedor", "neu",
      '<div class="es-toprow"><h2 class="title rise">O vencedor<br><span class="hl">acha o quê?</span></h2><p class="es-lead-r rise" style="--i:1">A nota veio dos fabricados. A prova de verdade é a contestação, que <b>nenhum modelo viu</b>.</p></div>\n'
      '<div class="r8-two">\n'
      f'<div class="r8-card rise" style="--i:2"><p class="lp-tag">MARCADOS PELO ELLIPTIC, POR TIPO</p><div class="a10-bars">{t_rows}</div>'
      '<p class="r8-t">As extremas são fáceis. As contextuais, com valores que existem, são o osso duro: <b>nenhuma regra de uma coluna</b> as acha.</p></div>\n'
      f'<div class="r8-card rise" style="--i:3"><p class="lp-tag">CONTESTADOS NOS 100 MAIS ESTRANHOS</p><div class="a10-bars">{c_rows}</div>'
      f'<p class="r8-t">De {R["contestados"]} contestados na base. O LOF e o Elliptic ficam no topo; as regras de uma coluna, em {REAIS["Z-Score"]["contestados_top100"]}.</p></div>\n'
      '</div>\n'
      f'<p class="r8-insight a9-dsi fx-in fragment" data-fragment-index="1"><b>{br(fm["taxa_anomalia"] * 100, 0)}% dos marcados foram contestados</b>, contra {br(fm["taxa_normal"] * 100, 2)}% dos demais: {br(fm["taxa_anomalia"] / fm["taxa_normal"], 0)} vezes mais.</p>\n'
      + FOOT,
      f"O que o vencedor acha de fato. À esquerda, no conjunto com os fabricados, que fração de cada tipo o Elliptic Envelope marcou: "
      f"{br(AU['extrema'] * 100, 1)}% das extremas, que são fáceis; {br(AU['contextual'] * 100, 1)}% das contextuais, o osso duro, porque "
      f"cada valor existe na base e só a combinação é estranha; e {br(AU['real'] * 100, 1)}% dos pedidos reais. À direita, a prova que "
      f"nenhum modelo viu: a contestação. Cada detector, ajustado na base inteira, ordena os 2.000 pedidos pelo score, e contamos quantos "
      f"dos {R['contestados']} contestados caem entre os 100 mais estranhos. "
      + ", ".join(f"{CURTO[r['modelo']]} {r['contestados_top100']}" for r in REA)
      + f". O LOF fica um à frente do Elliptic Envelope aqui, e os dois de combinação ficam bem acima das regras de uma coluna. No clique: "
        f"dos {fm['marcados']} pedidos que o modelo final marcou, {fm['contestados_marcados']} foram contestados, "
        f"{br(fm['taxa_anomalia'] * 100, 0)}%; entre os {br(R['n'] - fm['marcados'], 0)} restantes, só {cn_norm}, "
        f"{br(fm['taxa_normal'] * 100, 2)}%. Um pedido marcado tem {br(fm['taxa_anomalia'] / fm['taxa_normal'], 0)} vezes mais chance de "
        f"ser contestado. Os outros marcados não são todos inocentes: estão ali os erros de digitação e fraudes que ainda não foram "
        f"contestadas.")

# ================================================================== 27. mapa (PCA)
pv = R["pca_var"]
PC = np.array(R["pca_pontos"])
pxa, pxb = np.percentile(PC[:, 0], 0.5), np.percentile(PC[:, 0], 99.5)
pya, pyb = np.percentile(PC[:, 1], 0.5), np.percentile(PC[:, 1], 99.5)
px_ = lambda v: 90 + 620 * (min(max(v, pxa), pxb) - pxa) / (pxb - pxa)
py_ = lambda v: 700 - 620 * (min(max(v, pya), pyb) - pya) / (pyb - pya)
mapa = f'<path d="M70 50 V720 H740" fill="none" stroke="{TI}" stroke-width="3"/>' + pontos([(px_(a), py_(b)) for a, b, f_, c in PC if not f_], CZ, r=5, op=0.7)
mf = f'<path d="{"".join(forma("circ", px_(a), py_(b), 8) for a, b, f_, c in PC if f_)}" fill="{CI}" stroke="{B6}" stroke-width="2.5"/>'
mc = "".join(anel(px_(a), py_(b), 16, B6, 3, dur=f"{1.4 + 0.1 * (j % 5):.1f}s") for j, (a, b, f_, c) in enumerate(PC) if c)


def ic(kind):
    if kind == "n":
        p = f'<path d="{forma("circ", 20, 20, 9)}" fill="{CZ}"/>'
    elif kind == "a":
        p = f'<path d="{forma("circ", 20, 20, 10)}" fill="{CI}" stroke="{B6}" stroke-width="3"/>'
    else:
        p = f'<circle cx="20" cy="20" r="14" fill="none" stroke="{B6}" stroke-width="3"/>'
    return svg(40, 40, "Marcador", p, style="display:block;width:40px;height:40px;flex:none")


gl = (f'<div class="a9-gli">{ic("n")}<p class="a9-glt">normal</p><p class="a9-gln">{br(R["n"] - fm["marcados"], 0)} pedidos</p></div>'
      f'<div class="a9-gli">{ic("a")}<p class="a9-glt">anomalia (marcado)</p><p class="a9-gln">{fm["marcados"]} pedidos</p></div>'
      f'<div class="a9-gli">{ic("c")}<p class="a9-glt">contestado depois</p><p class="a9-gln">{R["contestados"]} pedidos</p></div>')
slide("pr-mapa", "",
      '<div class="vz-split">\n<div class="vz-info"><h2 class="title rise">As anomalias<br><span class="hl">num mapa</span></h2>\n'
      f'<p class="a9-it rise" style="--i:1">São 14 números por pedido: não dá para desenhar. A <b>PCA</b> espreme tudo em 2 eixos, que guardam <b>{br((pv[0] + pv[1]) * 100, 0)}%</b> da variação. As anomalias ficam na borda da nuvem.</p>\n'
      f'<div class="a9-gl rise" style="--i:2">{gl}</div>\n'
      f'<div class="lg lg-neu a10-lgb rise" style="--i:3"><p class="lg-k">LEGENDA</p><p class="lg-i"><b>PCA</b> = análise de componentes principais</p><p class="lg-i">em inglês: <i>Principal Component Analysis</i></p>'
      f'<p class="lg-i"><b>eixo 1</b> ({br(pv[0] * 100, 0)}%) e <b>eixo 2</b> ({br(pv[1] * 100, 0)}%) = misturas das colunas</p><p class="lg-i">A PCA é só para ver: o detector usa as 14 colunas</p></div>\n</div>\n'
      f'<div class="vz-chart r8-chart rise" style="--i:2">\n{svg(760, 792, f"{len(PC)} pedidos no mapa da PCA", mapa)}'
      f'{svg(760, 792, "Os pedidos marcados como anomalia, em ciano", mf, cls="fx-in fragment", extra=chr(32) + "data-fragment-index=" + chr(34) + "1" + chr(34))}'
      f'{svg(760, 792, "Anéis em volta dos pedidos contestados", mc, cls="fx-in fragment", extra=chr(32) + "data-fragment-index=" + chr(34) + "2" + chr(34))}\n'
      '<p class="vz-cap" style="left:90px;top:732px;width:300px">EIXO 1</p><p class="vz-cap" style="left:86px;top:6px;width:300px">EIXO 2</p>\n</div>\n</div>\n' + FOOT,
      f"Como ver 14 números de uma vez? A PCA, Principal Component Analysis, análise de componentes principais, já usada na aula 09, cria "
      f"dois eixos novos, misturas das colunas, que guardam a maior parte da variação: juntos, {br((pv[0] + pv[1]) * 100, 1)}%. Pouco, porque "
      f"as colunas desta base variam de jeitos diferentes; o mapa é só para ver. O mapa mostra {len(PC)} pedidos: 500 sorteados e todos os "
      f"{fm['marcados']} marcados. Primeiro clique: as anomalias, em ciano, ficam na borda e nas pontas da nuvem, longe do miolo. Segundo "
      f"clique: os anéis marcam os pedidos contestados; quase todos estão entre os marcados. Repare que algumas anomalias parecem perto do "
      f"miolo: o mapa perde 60% da informação, e o estranho delas está nas colunas que ele não mostra.")

# ================================================================== 28. perfil e lista
PF = R["perfil"]
PA, PN = PF["Anomalia"], PF["Normal"]
PROWS = [("contestados", f"{br(PA['contestado'] * 100, 0)}%", f"{br(PN['contestado'] * 100, 1)}%"),
         ("pedidos de madrugada", f"{br(PA['madrugada'] * 100, 0)}%", f"{br(PN['madrugada'] * 100, 1)}%"),
         ("pagos no crédito", f"{br(PA['credito'] * 100, 0)}%", f"{br(PN['credito'] * 100, 0)}%"),
         ("itens (mediana)", br(PA["itens"], 0), br(PN["itens"], 0)),
         ("valor (mediana)", f"R$ {br(PA['valor_total'], 2)}", f"R$ {br(PN['valor_total'], 2)}"),
         ("sessão (mediana)", f"{br(PA['tempo_sessao_min'], 1)} min", f"{br(PN['tempo_sessao_min'], 1)} min"),
         ("idade da conta (mediana)", f"{br(PA['idade_conta_dias'], 0)} dias", f"{br(PN['idade_conta_dias'], 0)} dias")]
ptab = ('<div class="a10-ptab"><div class="a10-prow r8-thead"><p class="r8-th"></p><p class="r8-th">ANOMALIA</p><p class="r8-th">NORMAL</p></div>'
        + "".join(f'<div class="a10-prow"><p class="a10-pl">{a}</p><p class="a10-pv a10-pv-a">{b}</p><p class="a10-pv">{c}</p></div>' for a, b, c in PROWS) + '</div>')
trs = ""
for i, t in enumerate(R["top"]):
    hora = t["hora"].replace(":", "h")
    erro = t["variavel"] == "valor_total" and t["valor"] > 2000
    desc = f"R$ {br(t['valor'], 2)} · {t['itens']} itens · {hora}" if erro else f"R$ {br(t['valor'], 2)} · {hora} · {br(t['distancia'], 1)} km"
    pill = '<p class="a10-er">sem a vírgula</p>' if erro else ('<p class="a10-ok">contestado</p>' if t["contestado"] == "Sim" else '<p class="a10-no">não contestado</p>')
    trs += f'<div class="a10-trow fx-in fragment" data-fragment-index="{1 if erro else 2}"><p class="a10-tid">{t["pedido_id"]}</p><p class="a10-tt">{desc}</p>{pill}</div>'
n_err = sum(1 for t in R["top"] if t["variavel"] == "valor_total" and t["valor"] > 2000)
n_con = sum(1 for t in R["top"] if t["contestado"] == "Sim")
slide("pr-perfil", "neu",
      f'<div class="es-toprow"><h2 class="title rise">Quem são<br><span class="hl">os {fm["marcados"]} estranhos?</span></h2><p class="es-lead-r rise" style="--i:1">O modelo só dá o score. Ler as colunas e o topo da lista diz <b>por que</b> cada pedido é estranho.</p></div>\n'
      '<div class="r8-two">\n'
      f'<div class="r8-card rise" style="--i:2"><p class="lp-tag">ANOMALIA × NORMAL</p>{ptab}</div>\n'
      f'<div class="r8-card rise" style="--i:3"><p class="lp-tag">OS 10 MAIORES SCORES</p><div class="a10-ptab">{trs}</div></div>\n'
      '</div>\n' + FOOT,
      f"Quem são os {fm['marcados']} pedidos marcados. À esquerda, a mesma comparação do notebook, anomalia contra normal: "
      f"{br(PA['contestado'] * 100, 0)}% dos marcados foram contestados, contra {br(PN['contestado'] * 100, 1)}% dos normais; "
      f"{br(PA['madrugada'] * 100, 0)}% são de madrugada, contra {br(PN['madrugada'] * 100, 1)}%; metade é no crédito. A mediana de itens e "
      f"de valor é maior entre os marcados: entram ali também as compras do mês muito grandes e os erros de digitação, não só fraude. À "
      f"direita, os 10 maiores scores. Primeiro clique: os {n_err} primeiros são os valores digitados sem a vírgula, como o "
      f"{R['top'][0]['pedido_id']}, de R$ {br(R['top'][0]['valor'], 2)}; não são fraude, são erro, e também merecem correção. Segundo "
      f"clique: os seguintes têm cara de fraude, com madrugada, conta criada há poucos dias, endereço a mais de 20 km e várias tentativas "
      f"de pagamento; {n_con} deles foram contestados. O {R['top'][4]['pedido_id']} não foi, ao menos ainda: conta de "
      f"{R['top'][4]['conta']} dias, {R['top'][4]['hora'].replace(':', 'h')} e {br(R['top'][4]['distancia'], 1)} km. É um bom caso para "
      f"a equipe olhar. O modelo aponta; a pessoa decide.")

# ================================================================== 29. salvar e pontuar pedidos novos
NV = R["novos"]
nrows = ""
for i, c in enumerate(NV):
    hora = c["hora_pedido"].replace(":", "h")
    pill = (f'<p class="a10-ok">anomalia · {br(c["score"], 1)}</p>' if c["anomalia"] else f'<p class="a10-no">normal · {br(c["score"], 1)}</p>')
    nrows += (f'<div class="a9-nrow a10-sv rise" style="--i:{i + 3}"><p class="r8-nid">{c["pedido_id"]}</p><div class="r8-nmid">'
              f'<p class="r8-np">{hora} · {c["itens"]} itens · R$ {br(c["valor_total"], 2)}</p>'
              f'<p class="r8-np">conta de {br(c["idade_conta_dias"], 0)} dia{"s" if c["idade_conta_dias"] != 1 else ""} · {c["tentativas_pagamento"]} tentativa{"s" if c["tentativas_pagamento"] != 1 else ""} · {br(c["distancia_km"], 1)} km</p></div>'
              f'{pill}</div>')
slide("pr-prever", "cy-bg",
      '<div class="es-toprow"><h2 class="title rise">Salvar<br><span class="hl">e pontuar</span></h2><p class="es-lead-r rise" style="--i:1">O arquivo guarda as medianas, as escalas e a <b>elipse</b>. Pedido novo? O score é a distância até ela; passou do limiar, vai para revisão.</p></div>\n'
      '<div class="r8-pv">\n<div class="r8-codecard rise" style="--i:2;width:680px"><p class="r8-cl"><span class="r8-cm"># o Pipeline inteiro vai para um arquivo</span></p><p class="r8-cl">joblib.dump(approach, arquivo_modelo)</p>'
      '<p class="r8-cl"><span class="r8-cm"># em outro dia, com pedidos novos</span></p><p class="r8-cl">modelo = joblib.load(arquivo_modelo)</p><p class="r8-cl">score = -modelo.score_samples(novos)</p>'
      '<p class="r8-cl">anomalia = modelo.predict(novos) == -1</p></div>\n'
      f'<div class="r8-ncard rise" style="--i:2"><p class="vz-k">5 PEDIDOS NOVOS · SCORE DE CADA UM</p>{nrows}</div>\n</div>\n'
      f'<p class="r8-callout fx-in fragment" data-fragment-index="1">Limiar: <b>{br(fm["limiar"], 1)}</b>, o score do último pedido marcado na base. Os dois de madrugada, com conta nova e várias tentativas, passam muito dele.</p>\n'
      + FOOT,
      f"A última etapa: usar o modelo. O joblib.dump grava o Pipeline inteiro: o que o pré-processamento aprendeu, as medianas, as "
      f"categorias e as escalas, e a elipse do Elliptic Envelope, com o centro, a covariância e o limiar. Em outro dia, o joblib.load "
      f"carrega o arquivo; o score_samples dá o score, que aqui é a distância de Mahalanobis ao quadrado até o centro da elipse, e o "
      f"predict devolve −1 para anomalia. Os cinco pedidos novos: "
      + "; ".join(f"o {c['pedido_id']}, às {c['hora_pedido'].replace(':', 'h')}, com {c['itens']} itens e R$ {br(c['valor_total'], 2)}, score {br(c['score'], 1)}, {'anomalia' if c['anomalia'] else 'normal'}" for c in NV)
      + f". No clique: o limiar é {br(fm['limiar'], 1)}, o score do último pedido marcado na base. O {NV[2]['pedido_id']} e o "
        f"{NV[4]['pedido_id']}, de madrugada, com conta nova, sessão de um minuto e várias tentativas, passam muito dele e vão para a fila "
        f"de revisão. O modelo não treinou de novo: só mediu a distância até a elipse.")

# ================================================================== 30. divisória 05
divisor("sec-encerramento", "05", "Encerramento", "Resumo, dúvidas e prática", cenas.ENCERRAMENTO,
        "Início do encerramento. As linhas em 3D ondulam enquanto a câmera passeia. Vamos recapitular a aula, abrir para dúvidas e partir "
        "para a prática no notebook.")

# ================================================================== 31. resumo
RS = ["Anomalia: aprender o normal", "Z-Score e IQR: uma coluna", "Floresta, vizinhos, cerca e rede", "Medir com anomalias fabricadas"]
slide("resumo", "rs-sm",
      '<h2 class="title rise">Resumo geral<br><span class="hl">e dúvidas</span></h2>\n<div class="fill">\n<div class="es-sum5">\n'
      + "".join(f'<div class="scard rise" style="--i:{i + 1}"><div class="ico"><x-icon name="Check"></x-icon></div><p class="stxt">{t}</p><p class="sst">Concluído</p></div>' for i, t in enumerate(RS))
      + '\n<div class="scard-hi rise" style="--i:5"><div class="ico"><x-icon name="Chat"></x-icon></div><p class="stxt">Dúvidas?</p><p class="sst">Agora</p></div>\n</div>\n</div>\n' + FOOT,
      f"Recapitule: anomalia é o dado que foge do padrão, pontual, contextual ou de combinação. Como quase nunca há rótulo, o modelo aprende "
      f"o normal e dá um score; os 5% mais estranhos vão para revisão. Os métodos estatísticos, Z-Score e IQR, olham uma coluna por vez: "
      f"são simples, mas não veem combinações e marcam demais. O Elliptic Envelope cerca o normal com uma elipse; o Isolation Forest conta "
      f"cortes até isolar; o LOF compara com os vizinhos; o One-Class SVM desenha uma cerca curva; o Autoencoder mede o erro de cópia. Para "
      f"comparar sem rótulo, o notebook fabrica anomalias e mede ROC-AUC, Average Precision, F1 e a fração marcada. Na base da aula, o "
      f"Elliptic Envelope venceu, e {br(fm['taxa_anomalia'] * 100, 0)}% dos pedidos que ele marcou foram contestados depois. Abra espaço "
      f"para perguntas.", trans=False)

# ================================================================== 32. vamos praticar?
win = ('<rect x="0" y="0" width="744" height="600" rx="28" fill="#FFFFFF"/><path d="M28 0 H716 A28 28 0 0 1 744 28 V56 H0 V28 A28 28 0 0 1 28 0 Z" fill="#0D24D9"/>'
       '<circle cx="34" cy="28" r="8" fill="#0BF4E3"/><circle cx="60" cy="28" r="8" fill="#FFFFFF" opacity="0.5"/><circle cx="86" cy="28" r="8" fill="#FFFFFF" opacity="0.5"/><rect x="132" y="20" width="220" height="16" rx="8" fill="#FFFFFF" opacity="0.35"/>'
       + "".join(f'<rect x="{x}" y="{y}" width="336" height="240" rx="16" fill="#F1F3FF" stroke="#D5DAEE" stroke-width="2"/>' for x, y in [(24, 76), (384, 76), (24, 332), (384, 332)]))
# 1. outliers pelo IQR (barras)
win += "".join(f'<rect x="64" y="{150 + 20 * j}" width="{240 * io[c] / max(io.values()):.1f}" height="13" rx="4" fill="{CI if c == "tentativas_pagamento" else AZ}"/>' for j, (c, _) in enumerate(ORDEM_IQR))
# 2. Isolation Forest à mão
wx = lin(cx0[0], cx0[1], 0, 0, 414, 694)
wy = lin(cx0[2], cx0[3], 0, 0, 296, 132)
win += pontos([(wx(a), wy(b)) for k, (a, b) in enumerate(FP) if k != ian], CZ, r=4)
win += f'<path d="{"".join(forma("circ", wx(FP[ian][0]), wy(FP[ian][1]), 6))}" fill="{CI}" stroke="{B6}" stroke-width="2"/>'
for c in ca_:
    x0, x1, y0, y1 = c["caixa"]
    win += (f'<path d="M{wx(c["valor"]):.1f} {wy(y0):.1f}V{wy(y1):.1f}" stroke="{B6}" stroke-width="3"/>' if c["eixo"] == 0
            else f'<path d="M{wx(x0):.1f} {wy(c["valor"]):.1f}H{wx(x1):.1f}" stroke="{B6}" stroke-width="3"/>')
# 3. ROC-AUC por detector
win += "".join(f'<rect x="{60 + 40 * j}" y="{552 - 170 * (r["roc_auc"] - 0.5) / 0.45:.1f}" width="28" height="{170 * (r["roc_auc"] - 0.5) / 0.45:.1f}" rx="4" fill="{CI if r["modelo"] == VENC else AZ}"/>' for j, r in enumerate(ORD_ROC))
# 4. mapa das anomalias
wpx = lambda v: 414 + 280 * (min(max(v, pxa), pxb) - pxa) / (pxb - pxa)
wpy = lambda v: 552 - 170 * (min(max(v, pya), pyb) - pya) / (pyb - pya)
win += pontos([(wpx(a), wpy(b)) for a, b, f_, c in PC[::2] if not f_], CZ, r=3, op=0.7)
win += f'<path d="{"".join(forma("circ", wpx(a), wpy(b), 4.5) for a, b, f_, c in PC if f_)}" fill="{CI}" stroke="{B6}" stroke-width="1.5"/>'
win += "".join(f'<rect x="{x}" y="{y}" width="336" height="240" rx="16" fill="none" stroke="#0BF4E3" stroke-width="6" opacity="{1 if j == 0 else 0}">'
               f'<animate attributeName="opacity" values="{";".join("1" if q == j else "0" for q in range(4))};{1 if j == 0 else 0}" dur="8s" begin="0s" repeatCount="indefinite"/></rect>'
               for j, (x, y) in enumerate([(24, 76), (384, 76), (24, 332), (384, 332)]))
PILLS = ["Z-Score e IQR", "Hora cíclica", "Isolation Forest", "LOF", "One-Class SVM", "Elliptic Envelope", "Autoencoder", "Anomalias sintéticas", "joblib"]
COLAB = "https://colab.research.google.com/drive/1XS-hEcxXeOlY_nuDrV_K9w40u0ZHj5aI"
slide("praticar", "es-neu",
      f'<div class="es-pwin rise" style="--i:2">{svg(744, 600, "Janela de notebook com quatro saídas que se destacam uma de cada vez: outliers pelo IQR por coluna, os cortes do Isolation Forest, o ROC-AUC de cada detector com o vencedor em ciano e o mapa das anomalias", win, style="display:block;width:744px;height:600px")}'
      '<p class="es-plbl" style="left:40px;top:88px">outliers pelo IQR</p><p class="es-plbl" style="left:400px;top:88px">Isolation Forest à mão</p><p class="es-plbl" style="left:40px;top:344px">ROC-AUC por detector</p><p class="es-plbl" style="left:400px;top:344px">anomalias no mapa</p></div>\n'
      '<div class="es-head rise" style="--i:0"><p class="eyebrow">MÃOS NA MASSA</p><h2 class="title">Vamos<br><span class="hl">praticar?</span></h2></div>\n'
      '<div class="es-pcol">\n<p class="es-grp-s rise" style="--i:1">Abra o notebook no Google Colab: ache os pedidos fora do padrão, compare sete detectores e pontue pedidos novos.</p>\n'
      '<div class="es-ppills rise" style="--i:2">' + "".join(f'<p class="es-ppill">{p}</p>' for p in PILLS) + '</div>\n'
      f'<div class="rise" style="--i:3"><div class="es-btn2"><p class="es-btn2-t"><a href="{COLAB}" target="_blank" rel="noopener">Abrir o notebook</a></p><svg aria-label="Ícone de abrir em outra tela" width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="#0D24D9" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg"><path d="M14 4h6v6"/><path d="M20 4l-9 9"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg></div></div>\n</div>\n'
      + FOOT,
      f"Hora da prática. O botão abre no Google Colab o notebook da aula, com a base pedidos_app_supermercado_2025.csv: 2.000 pedidos e "
      f"nenhuma coluna de anomalia. O roteiro é o dos slides. Obtenção: lacunas, resumo das colunas e os outliers de cada coluna pelo IQR. "
      f"A hora como relógio, com seno e cosseno. Os métodos estatísticos à mão: Z-Score clássico e robusto, IQR, e a elipse que pega o "
      f"pedido {J['pedido_id']}. O Isolation Forest à mão, contando os cortes. As anomalias sintéticas, contextuais e extremas. O pipeline "
      f"de pré-processamento, os sete detectores com a grade de parâmetros e a comparação pelo ROC-AUC, Average Precision, F1 e fração "
      f"marcada. O perfil das anomalias, o mapa da PCA e a conferência com a contestação. Por fim, o modelo salvo com joblib pontua 5 "
      f"pedidos novos. Desafios no fim do notebook: mudar a contaminação para 2% e para 10% e ver quantos contestados entram; tirar a hora "
      f"cíclica e ver o que muda; e trocar o vencedor pelo LOF. A janela à direita mostra quatro saídas do notebook, destacadas uma de cada "
      f"vez.")

# ================================================================== 33. obrigado
slide("obrigado", "closing", cenas.embed(0, 0, 1920, 1080, cenas.OBRIGADO)
      + '\n<p class="eyebrow rise">CIÊNCIA DE DADOS · Aprendizado de Máquina</p>\n<h2 class="display rise" style="--i:1">Obrigado!</h2>',
      "Encerramento da aula 10, detecção de anomalias na prática.", trans=False)

# ------------------------------------------------------------------ grava
ORDEM = ["cover", "quiz", "pergunta", "agenda", "sec-introducao", "intro-tipos", "intro-tarefa", "intro-base", "intro-hora",
         "sec-estatisticos", "est-zscore", "est-iqr", "est-juntas",
         "sec-ml", "ml-iforest", "ml-iforest-media", "ml-lof", "ml-ocsvm", "ml-autoencoder", "ml-comparar",
         "sec-pratica", "pr-fluxo", "pr-sinteticas", "pr-metricas", "pr-resultados", "pr-vencedor", "pr-mapa", "pr-perfil", "pr-prever",
         "sec-encerramento", "resumo", "praticar", "obrigado"]
assert set(ORDEM) == set(SLIDES), set(ORDEM) ^ set(SLIDES)
for f in os.listdir(SL):
    if f.endswith(".html") and f[:-5] not in SLIDES:
        os.remove(os.path.join(SL, f))
for k, v in SLIDES.items():
    open(os.path.join(SL, k + ".html"), "w", encoding="utf-8", newline="\n").write(v)

css_path = os.path.join(PROJ, "deck.css")
css = open(css_path, encoding="utf-8").read()
marca = "/* ---------------------------------------------------------------- deck 10: detecção de anomalias */"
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
        "s2": {"description": "Introdução: tipos de anomalia, aprender o normal sem rótulo, a base de pedidos e a hora como relógio.", "start": "sec-introducao"},
        "s3": {"description": "Métodos estatísticos: Z-Score clássico e robusto, as cercas do IQR e por que uma coluna por vez não basta.", "start": "sec-estatisticos"},
        "s4": {"description": "Aprendizado de máquina: Isolation Forest até convergir, LOF, One-Class SVM, Autoencoder e a comparação.", "start": "sec-ml"},
        "s5": {"description": "Detecção na prática: o pipeline, as anomalias fabricadas, as medidas, a prova dos sete detectores, a contestação, o perfil e os pedidos novos.", "start": "sec-pratica"},
        "s6": {"description": "Encerramento: resumo, dúvidas e prática no notebook.", "start": "sec-encerramento"},
    },
    "title": "10 - Ciência de Dados - Detecção de anomalias na prática",
}
json.dump(deck, open(os.path.join(PROJ, "deck.json"), "w", encoding="utf-8"), ensure_ascii=False)
for k in ORDEM:
    print(f"{k:18s} {len(SLIDES[k].encode('utf-8')):6d} bytes")
print("slides:", len(ORDEM))
