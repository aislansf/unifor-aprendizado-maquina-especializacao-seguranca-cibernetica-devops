"""Monta o notebook "10 - Ciência de Dados - Detecção de anomalias na prática" em Notebooks/.

Uso:  python gerar_notebook.py [--executar]
Com --executar, roda o notebook (nbclient) e salva com as saídas.
"""
import json
import os
import sys

import nbformat as nbf

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
SAIDA = os.path.join(RAIZ, "Notebooks", "10 - Ciência de Dados - Detecção de anomalias na prática.ipynb")
R = json.load(open(os.path.join(AQUI, "analise.json"), encoding="utf-8"))


def br(v, c=1):
    s = f"{v:,.{c}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def pct(v, c=1):
    return br(100 * v, c) + "%"


CELLS = []


def md(s):
    CELLS.append(nbf.v4.new_markdown_cell(s.strip("\n")))


def code(s):
    CELLS.append(nbf.v4.new_code_cell(s.strip("\n")))


RES = {x["modelo"]: x for x in R["resultados"]}
W = R["vencedor"]
Z = R["z"]
J = R["juntas"]
IF = R["iforest"]
FIN = R["final"]
AUG = R["aumentado"]
PF = R["perfil"]
SIN = R["sinteticas"]

# =====================================================================================
md(f"""
# 10 - Ciência de Dados - Detecção de anomalias na prática
## Prática: quais pedidos fogem do padrão?

A pergunta do negócio: **quais pedidos de entrega merecem uma segunda olhada antes de sair da loja?** Um pedido estranho pode ser uma fraude (cartão roubado), um erro de digitação ou só um cliente diferente. A equipe consegue revisar cerca de **5% dos pedidos**; o modelo precisa dizer quais.

Como no agrupamento (aula 09), **não existe resposta certa** na base: nenhuma coluna diz quem é anômalo. O modelo aprende como é um pedido **normal** e aponta quem foge dele. É **detecção de anomalias** (*anomaly detection*), uma tarefa de aprendizado **não supervisionado**.

Comparamos 7 detectores com `GridSearchCV` e reamostragem, na mesma estrutura dos notebooks de regressão (aula 08) e de agrupamento (aula 09). Roteiro, o mesmo dos slides:

1. **Obtenção de dados**: leitura, mapa de tipos, lacunas e outliers por coluna
2. **Padronização de variáveis**: a hora vira seno e cosseno
3. **Métodos estatísticos à mão**: Z-Score, Z-Score robusto e por que uma coluna por vez não basta
4. **Isolation Forest à mão**: cortes aleatórios até isolar um pedido
5. **Anomalias sintéticas**: como avaliar sem rótulo
6. **Pipeline de pré-processamento**
7. **Detectores feitos à mão**: Z-Score, IQR e Autoencoder com cara de scikit-learn
8. **Validação**: divisões e métricas (ROC-AUC, Average Precision e F1)
9. **Modelos e hiperparâmetros**
10. **Análise comparativa** dos 7 detectores
11. **Resultados e modelo vencedor**
12. **Ajuste final do vencedor** nos pedidos reais
13. **Perfil das anomalias**
14. **Salvar e pontuar** pedidos novos

A coluna `contestado` **não entra** na detecção: ela só serve, no fim, para conferir se os pedidos apontados fazem sentido.
""")

md("""
## 0. Bibliotecas

Tudo já vem instalado no Google Colab.
""")
code("""
import os
os.environ["PYTHONWARNINGS"] = "ignore"     # silencia avisos também nos processos paralelos
import warnings
warnings.filterwarnings("ignore")

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from IPython.display import Markdown, display

from sklearn.base import BaseEstimator, OutlierMixin, clone
from sklearn.compose import ColumnTransformer
from sklearn.covariance import EllipticEnvelope
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score
from sklearn.model_selection import GridSearchCV, cross_validate
from sklearn.neighbors import LocalOutlierFactor
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import OneClassSVM

sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (9, 5)
AZUL, CIANO, TINTA, CINZA, LARANJA = "#2942F2", "#0BF4E3", "#121728", "#9AA3B5", "#E8930C"

RANDOM_STATE = 42
N_SPLITS = 10          # reamostragens na comparação (use 3 para um teste rápido)
SAMPLE_FRAC = 0.8      # fração dos dados em cada reamostragem
CONTAMINATION = 0.05   # fração esperada de anomalias: define quantas são injetadas e o limiar dos modelos
""")

# ------------------------------------------------------------------------------- 1
md("""
## 1. Obtenção de dados

### 1.1 Leitura

O arquivo é lido da pasta `Datasets/`, ao lado de `Notebooks/` (por isso o `../`). Cada linha é **um pedido** de entrega feito pelo App, pelo Site ou pelo WhatsApp em 2025.
""")
code("""
df_raw = pd.read_csv("../Datasets/pedidos_app_supermercado_2025.csv")
print(f"{len(df_raw)} pedidos e {df_raw.shape[1]} colunas")
df_raw.head()
""")
md("""
### 1.2 Mapa de tipos

Repare: **não há coluna dizendo quem é anômalo**. A `contestado` chega semanas depois (quando o titular do cartão reclama) e cobre só uma parte dos problemas: por isso ela fica **fora** da detecção e serve só para interpretar o resultado no fim, como a `sleep_efficiency` do notebook de referência.

| Coluna | O que guarda | Tipo | Papel |
|---|---|---|---|
| `pedido_id` | identificador do pedido | identificador | fica de fora |
| `canal` | App, Site ou WhatsApp | nominal | detecção |
| `forma_pagamento` | Pix, Crédito, Débito ou Dinheiro (na entrega) | nominal | detecção |
| `hora_pedido` | horário em que o pedido foi fechado (HH:MM) | cíclica | detecção (vira seno e cosseno) |
| `itens` | quantidade de itens no carrinho | discreta | detecção |
| `valor_total` | R$ do pedido, já com o desconto | contínua | detecção |
| `desconto_pct` | % de desconto dos cupons | contínua | detecção |
| `distancia_km` | km da loja até o endereço de entrega | contínua | detecção |
| `tempo_sessao_min` | minutos entre abrir o App e fechar o pedido | contínua | detecção |
| `tentativas_pagamento` | quantas vezes o pagamento foi tentado | discreta | detecção |
| `idade_conta_dias` | dias desde o cadastro do cliente | discreta | detecção |
| `contestado` | "Sim" se o titular do cartão disse que não fez a compra | nominal | **só interpretação** |
""")
code("""
NUMERICAS = ["itens", "valor_total", "desconto_pct", "distancia_km", "tempo_sessao_min",
             "tentativas_pagamento", "idade_conta_dias"]
df_raw[NUMERICAS].describe().round(2)
""")
d = R["descr"]
md(f"""
**O que observar:** as colunas vivem em escalas muito diferentes: as tentativas vão de 1 a 6, a distância de {br(d['distancia_km']['min'])} a {br(d['distancia_km']['max'])} km e a idade da conta de 0 a {br(d['idade_conta_dias']['max'], 0)} dias. O máximo do `valor_total`, R$ {br(R['valor_top'][0], 2)}, é suspeito: a mediana é R$ {br(d['valor_total']['50%'], 2)}. A seção 1.4 olha de perto.
""")
md("""
### 1.3 Lacunas
""")
code("""
lacunas = df_raw.isna().sum()
lacunas = lacunas[lacunas > 0].sort_values(ascending=False)
display(lacunas.to_frame("lacunas").assign(**{"% dos pedidos": (lacunas / len(df_raw) * 100).round(1)}))
print("pedidos contestados:", (df_raw["contestado"] == "Sim").sum())
""")
lac = R["lacunas"]
md(f"""
**O que observar:** faltam o tempo de sessão de {lac['tempo_sessao_min']} pedidos (o App não registrou) e a distância de {lac['distancia_km']}. Ninguém vai ser apagado: na seção 6, o pipeline **preenche** cada lacuna com a mediana da coluna (aula 03). Só {R['contestados']} dos {br(R['n'], 0)} pedidos foram contestados: pouco demais para treinar um classificador, e chegam tarde demais.
""")
md("""
### 1.4 Outliers pelo IQR, coluna por coluna

O mesmo critério da aula 03: um valor é discrepante se fica abaixo de Q1 − 1,5 · IQR ou acima de Q3 + 1,5 · IQR.

- **Q1** e **Q3**: primeiro e terceiro quartis (25% e 75% dos valores ficam abaixo deles);
- **IQR** (*interquartile range*, intervalo interquartil) = Q3 − Q1.
""")
code("""
def outliers_iqr(coluna, fator=1.5):
    q1, q3 = coluna.quantile([0.25, 0.75])
    iqr = q3 - q1
    return (coluna < q1 - fator * iqr) | (coluna > q3 + fator * iqr)

marcados_iqr = df_raw[NUMERICAS].apply(outliers_iqr)
display(marcados_iqr.sum().to_frame("outliers"))
print(f"pedidos com ao menos uma coluna fora da cerca: {marcados_iqr.any(axis=1).sum()} "
      f"({marcados_iqr.any(axis=1).mean():.1%})")
""")
code("""
fig, ax = plt.subplots(figsize=(10, 3))
sns.boxplot(x=df_raw["valor_total"], color=AZUL, ax=ax, flierprops={"markerfacecolor": LARANJA, "markeredgecolor": LARANJA})
ax.set_title("Valor total (R$): os pontos laranja são os outliers")
plt.show()
print(df_raw["valor_total"].sort_values(ascending=False).head(8).round(2).tolist())
""")
io = R["iqr_outliers"]
md(f"""
**O que observar:**

- no `valor_total` aparecem R$ {br(R['valor_top'][0], 2)} e R$ {br(R['valor_top'][1], 2)}: valores dez vezes maiores que o normal, **erros de digitação** (a vírgula esquecida). Uma anomalia nem sempre é fraude: às vezes é um erro;
- as tentativas de pagamento têm {io['tentativas_pagamento']} "outliers": como quase todo pedido paga de primeira, a cerca fica colada em 1, e qualquer segunda tentativa vira outlier;
- olhando as 7 colunas, uma de cada vez, **523 pedidos (26,2%)** caem fora de alguma cerca. É muito mais que os 5% que a equipe consegue revisar. A regra do IQR, sozinha e coluna por coluna, não serve para escolher os pedidos suspeitos: é o que as próximas seções resolvem.
""")

# ------------------------------------------------------------------------------- 2
md("""
## 2. Padronização de variáveis

- **Hora cíclica:** 23h e 1h estão a 2 horas de distância, mas como número a diferença é 22. A hora vira um ponto num círculo (um relógio): **seno** e **cosseno** do ângulo, com 24 horas = uma volta;
- `pedido_id` sai (só identifica);
- `contestado` fica de fora da detecção.
""")
code("""
df = df_raw.copy()

# Hora -> ângulo no relógio de 24 h -> seno e cosseno
hora_min = df["hora_pedido"].str.split(":", expand=True).astype(int)
hora = hora_min[0] + hora_min[1] / 60
df["hora_sin"] = np.sin(2 * np.pi * hora / 24)
df["hora_cos"] = np.cos(2 * np.pi * hora / 24)
df = df.drop(columns=["pedido_id", "hora_pedido"])

# Grupos de variáveis
target_column = "contestado"   # NÃO entra na detecção; serve para interpretar as anomalias
nominal_columns = ["canal", "forma_pagamento"]
cyclical_columns = ["hora_sin", "hora_cos"]
numeric_columns = NUMERICAS

X = df.drop(columns=[target_column])
y = df[target_column]


def no_relogio(h):
    return np.array([np.sin(2 * np.pi * h / 24), np.cos(2 * np.pi * h / 24)])


print(f"23h até 1h:  como número = {abs(23 - 1)}  |  no relógio = {np.linalg.norm(no_relogio(23) - no_relogio(1)):.3f}")
print(f"13h até 15h: como número = {abs(13 - 15)}   |  no relógio = {np.linalg.norm(no_relogio(13) - no_relogio(15)):.3f}")
print(f"0h até 12h:  como número = 12  |  no relógio = {np.linalg.norm(no_relogio(0) - no_relogio(12)):.3f} (o máximo: lados opostos)")
display(X.head())
""")
code("""
fig, eixos = plt.subplots(1, 2, figsize=(14, 4.5))
eixos[0].hist(hora, bins=24, range=(0, 24), color=AZUL, edgecolor="white")
eixos[0].set_title("Pedidos por hora do dia")
eixos[0].set_xlabel("hora")
eixos[1].scatter(df["hora_sin"], df["hora_cos"], s=12, color=AZUL, alpha=0.4)
eixos[1].set_aspect("equal")
eixos[1].set_title("A mesma hora no relógio (seno x cosseno)")
eixos[1].set_xlabel("seno")
eixos[1].set_ylabel("cosseno")
plt.show()
""")
he = R["hora_ex"]
md(f"""
**O que observar:** 23h e 1h ficam a {br(he['23_01_ciclico'], 3)} no relógio, a mesma distância de 13h a 15h; 0h e 12h, em lados opostos, ficam a {br(he['12_00_ciclico'], 3)}, o máximo. O histograma mostra os três picos (manhã cedo, almoço e noite) e a madrugada quase vazia: só {R['madrugada']} pedidos antes das 6h. Um pedido às 3h já é raro **por si só**.
""")

# ------------------------------------------------------------------------------- 3
md(f"""
## 3. Métodos estatísticos à mão

### 3.1 Z-Score: clássico e robusto

O **Z-Score** mede a quantos desvios padrão um valor está da média: **z = (x − μ) / σ**. Uma regra comum: |z| > 3 é anomalia.

- **x** = o valor; **μ** (mi) = a média; **σ** (sigma) = o desvio padrão.

O problema: os próprios valores estranhos **puxam** a média e **inflam** o desvio, e acabam se escondendo (efeito *masking*, mascaramento). O **Z-Score robusto** (ou modificado) troca a média pela **mediana** e o desvio pelo **MAD** (*median absolute deviation*, desvio absoluto mediano): z = (x − mediana) / (1,4826 · MAD), com limite 3,5. O 1,4826 deixa o MAD na mesma escala do σ quando os dados são normais.

O pedido {Z['exemplo']['pedido_id']} tem só {Z['exemplo']['itens']} itens e custou R$ {br(Z['exemplo']['valor'], 2)}.
""")
code(f"""
valor = df_raw["valor_total"]
mu, sigma = valor.mean(), valor.std(ddof=0)
mediana = valor.median()
mad = 1.4826 * (valor - mediana).abs().median()
sem_erros = valor.sort_values().iloc[:-6]                  # sem os 6 maiores (os erros de digitação)

print(f"média = R$ {{mu:.2f}} | desvio = R$ {{sigma:.2f}}   (sem os 6 maiores: R$ {{sem_erros.mean():.2f}} e R$ {{sem_erros.std(ddof=0):.2f}})")
print(f"mediana = R$ {{mediana:.2f}} | 1,4826·MAD = R$ {{mad:.2f}}")
print(f"marcados pelo z clássico (|z| > 3):   {{((valor - mu).abs() / sigma > 3).sum()}}")
print(f"marcados pelo z robusto (|z| > 3,5):  {{((valor - mediana).abs() / mad > 3.5).sum()}}")

pedido = df_raw.loc[df_raw["pedido_id"] == {Z['exemplo']['pedido_id']}].iloc[0]
print(f"\\npedido {{pedido['pedido_id']}}: {{pedido['itens']}} itens, R$ {{pedido['valor_total']:.2f}}")
print(f"  z clássico = {{(pedido['valor_total'] - mu) / sigma:.2f}}  |  z robusto = {{(pedido['valor_total'] - mediana) / mad:.2f}}")
""")
md(f"""
**O que observar:**

- os erros de digitação levam o desvio de R$ {br(Z['desvio_sem_erros'], 2)} para R$ {br(Z['desvio'], 2)}: o limite do z clássico sobe para R$ {br(Z['limite_classico'], 2)}, e o pedido {Z['exemplo']['pedido_id']} passa com z = {br(Z['exemplo']['z_classico'], 2)}. O z clássico marca só {Z['marca_classico']} pedidos: está **cego**;
- o z robusto não se deixa puxar: com a mediana (R$ {br(Z['mediana'], 2)}) e o MAD, o mesmo pedido tem z = {br(Z['exemplo']['z_robusto'], 2)}, bem acima de 3,5. Só que ele marca **{Z['marca_robusto']} pedidos**, quase todas as compras do mês grandes e legítimas: está **desconfiado demais**;
- o problema de fundo: um carrinho de R$ 968 é normal com 80 itens e estranho com 9. **Uma coluna por vez não vê a combinação.**
""")
md(f"""
### 3.2 Uma coluna por vez não basta

O pedido {J['pedido_id']} tem {J['itens']} itens (normal) e R$ {br(J['valor'], 2)} (normal, abaixo da cerca do IQR, R$ {br(J['cercas_valor'][1], 2)}). Sozinhas, as duas colunas passam. Juntas, não: quase todo pedido de R$ 700 tem 60 itens.

O **Elliptic Envelope** (envelope elíptico) desenha uma **elipse** em volta dos pedidos normais, considerando como as colunas andam juntas (a covariância). A distância usada é a de **Mahalanobis**: quantos "desvios" o pedido está do centro, medidos na direção da elipse. Para não ser puxada pelos próprios outliers, a elipse é estimada só com o miolo dos dados (MCD, *Minimum Covariance Determinant*, covariância de determinante mínimo).
""")
code(f"""
duas = df_raw.loc[df_raw["valor_total"] < 1500, ["pedido_id", "itens", "valor_total"]]   # sem os erros de digitação, para o desenho
M = duas[["itens", "valor_total"]].to_numpy(float)
elipse = EllipticEnvelope(contamination=CONTAMINATION, random_state=RANDOM_STATE).fit(M)
d2 = elipse.mahalanobis(M)                                 # distância de Mahalanobis ao quadrado

i = np.where(duas["pedido_id"] == {J['pedido_id']})[0][0]
print(f"pedido {J['pedido_id']}: {{M[i, 0]:.0f}} itens, R$ {{M[i, 1]:.2f}}")
print(f"  Mahalanobis² = {{d2[i]:.1f}}  |  limite da elipse = {{-elipse.offset_:.1f}}  ->  {{'ANOMALIA' if elipse.predict(M[i:i + 1])[0] == -1 else 'normal'}}")

xx, yy = np.meshgrid(np.linspace(0, 125, 300), np.linspace(-50, 1550, 300))
zz = elipse.decision_function(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)
fig, ax = plt.subplots(figsize=(10, 6))
fora = elipse.predict(M) == -1
ax.scatter(M[~fora, 0], M[~fora, 1], s=10, color=AZUL, alpha=0.4, label="dentro da elipse")
ax.scatter(M[fora, 0], M[fora, 1], s=22, color=LARANJA, label="fora da elipse")
ax.contour(xx, yy, zz, levels=[0], colors=[CIANO], linewidths=3)
q1, q3 = duas["valor_total"].quantile([0.25, 0.75])
ax.axhline(q3 + 1.5 * (q3 - q1), color=TINTA, linestyle="--", label="cerca do IQR no valor")
ax.scatter(*M[i], s=320, facecolor="none", edgecolor=TINTA, linewidth=3, label=f"pedido {J['pedido_id']}")
ax.set_xlabel("itens")
ax.set_ylabel("valor total (R$)")
ax.set_title("Elliptic Envelope: a elipse (ciano) vê a combinação de itens e valor")
ax.legend()
plt.show()
""")
md(f"""
**O que observar:** o pedido {J['pedido_id']} fica **abaixo** da cerca do IQR, mas **longe da elipse**: Mahalanobis² = {br(J['mahal2'], 1)}, mais de três vezes o limite ({br(J['limite2'], 1)}). A elipse é inclinada porque itens e valor crescem juntos; pedidos grandes com muitos itens ficam **dentro** dela. É a primeira ideia que vê **combinações**: os detectores da comparação (seção 9) partem daqui.
""")

# ------------------------------------------------------------------------------- 4
ca, cn = IF["cortes_anomalo"], IF["cortes_normal"]
md(f"""
## 4. Isolation Forest à mão

O **Isolation Forest** (floresta de isolamento) não mede distância nenhuma. Ele faz um jogo de **adivinhação**: sorteia uma coluna e um ponto de corte, guarda o lado onde está o pedido, e repete até o pedido ficar **sozinho**. Um pedido estranho fica sozinho com **poucos cortes**; um pedido comum, no meio da multidão, precisa de **muitos**.

Para dar para desenhar: 60 pedidos e só duas colunas (itens e valor), padronizadas. Um deles é o {J['pedido_id']} da seção 3.2.
""")
code(f"""
def isolar(P, alvo, rng, max_cortes=40):
    \"\"\"Cortes aleatórios (como numa árvore do Isolation Forest) até o pedido `alvo` ficar sozinho.\"\"\"
    restam = np.arange(len(P))
    cortes = []
    while len(restam) > 1 and len(cortes) < max_cortes:
        coluna = rng.integers(0, 2)                                    # sorteia a coluna
        lo, hi = P[restam, coluna].min(), P[restam, coluna].max()
        if hi - lo < 1e-9:
            continue
        corte = rng.uniform(lo, hi)                                    # sorteia o ponto de corte
        lado = P[alvo, coluna] < corte
        restam = restam[(P[restam, coluna] < corte) == lado]           # fica só o lado do alvo
        cortes.append((["itens", "valor"][coluna], corte, len(restam)))
    return cortes


rng = np.random.default_rng(3)
comuns = M[M[:, 1] / M[:, 0] < 25]
P = np.vstack([comuns[rng.choice(len(comuns), 59, replace=False)], M[i]])   # 59 pedidos comuns + o {J['pedido_id']}
P = (P - P.mean(axis=0)) / P.std(axis=0)
anomalo = len(P) - 1
comum = int(np.argmin(((P - np.median(P, axis=0)) ** 2).sum(axis=1)))       # o pedido mais central

for nome, alvo, semente in [("pedido {J['pedido_id']}", anomalo, {IF['semente']}), ("pedido comum", comum, {IF['semente'] + 1000})]:
    cortes = isolar(P, alvo, np.random.default_rng(semente))
    print(f"{{nome}}: sozinho depois de {{len(cortes)}} cortes")
    for c, (coluna, valor_corte, restam) in enumerate(cortes, 1):
        print(f"   corte {{c}}: {{coluna}} < {{valor_corte:+.2f}}?  restam {{restam}} pedidos")
""")
code("""
caminhos_a = [len(isolar(P, anomalo, np.random.default_rng(10_000 + t))) for t in range(200)]
caminhos_c = [len(isolar(P, comum, np.random.default_rng(20_000 + t))) for t in range(200)]
arvores = np.arange(1, 201)
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(arvores, np.cumsum(caminhos_c) / arvores, color=AZUL, linewidth=2.5, label="pedido comum")
ax.plot(arvores, np.cumsum(caminhos_a) / arvores, color=LARANJA, linewidth=2.5, label="pedido estranho")
ax.set_xlabel("número de árvores")
ax.set_ylabel("média de cortes até isolar")
ax.set_title("Com mais árvores, a média de cortes para de mudar")
ax.legend()
plt.show()
for t in [1, 10, 50, 100, 200]:
    print(f"{t:3d} árvores: comum = {np.mean(caminhos_c[:t]):.2f} cortes | estranho = {np.mean(caminhos_a[:t]):.2f} cortes")
""")
md(f"""
**O que observar:**

- nesta árvore, o pedido estranho fica sozinho em **{len(ca)} cortes**; o comum precisa de **{len(cn)}**, porque a cada corte ainda sobra gente parecida com ele;
- uma árvore só é sorte: a contagem muda a cada sorteio. Com muitas árvores, a **média** se estabiliza: cerca de {br(IF['media_anomalo'][-1], 1)} cortes para o estranho e {br(IF['media_normal'][-1], 1)} para o comum. O `IsolationForest` usa essa média (normalizada) como score: **poucos cortes = mais anômalo**;
- é por isso que o parâmetro `n_estimators` (número de árvores) importa: com poucas árvores, o score oscila.
""")

# ------------------------------------------------------------------------------- 5
md(f"""
## 5. Anomalias sintéticas (para avaliação)

Como a base não diz quem é anômalo, não há como calcular acerto. A saída, a mesma do notebook de referência: **criar pedidos artificiais de rótulo conhecido** e ver se cada detector os encontra no meio dos reais. Dois tipos:

- **Contextuais:** cada coluna (ou o par seno/cosseno da hora) vem de um pedido diferente. Cada valor isolado é plausível, mas a combinação não é (ex.: 26 itens com R$ 476 e 27% de desconto, de três pedidos distintos);
- **Extremas:** um pedido real com 1 a 3 colunas numéricas empurradas para além do máximo observado.

Elas formam `CONTAMINATION` (5%) do conjunto aumentado `X_aug`, com rótulo `y_aug = 1`; os pedidos reais recebem rótulo 0. Os rótulos servem **só** para as métricas: os detectores não os veem.

> Os pedidos reais também têm anomalias verdadeiras (fraudes e erros), que aqui ficam com rótulo 0. Por isso, as métricas são uma estimativa **conservadora**.
""")
code("""
def make_synthetic_anomalies(X, n, random_state=None):
    rng = np.random.RandomState(random_state)
    n_contextual = n // 2
    n_extreme = n - n_contextual

    # Contextuais: cada grupo de variáveis vem de um pedido sorteado diferente
    groups = [[c] for c in nominal_columns + numeric_columns] + [cyclical_columns]
    data = {}
    for group in groups:
        idx = rng.randint(0, len(X), n_contextual)
        for c in group:
            data[c] = X[c].to_numpy()[idx]
    contextual = pd.DataFrame(data)[X.columns]

    # Extremas: 1 a 3 variáveis numéricas acima do máximo observado (+1 a 3 IQR)
    num = X[numeric_columns]
    iqr = num.quantile(0.75) - num.quantile(0.25)
    iqr = iqr.where(iqr > 0, num.std())
    extreme = X.iloc[rng.randint(0, len(X), n_extreme)].reset_index(drop=True)
    extreme[numeric_columns] = extreme[numeric_columns].astype(float)
    for i in range(n_extreme):
        for c in rng.choice(numeric_columns, rng.randint(1, 4), replace=False):
            extreme.loc[i, c] = num[c].max() + rng.uniform(1, 3) * iqr[c]

    synthetic = pd.concat([contextual, extreme], ignore_index=True)
    kind = np.array(["contextual"] * n_contextual + ["extrema"] * n_extreme)
    return synthetic, kind


n_anomalies = int(round(CONTAMINATION / (1 - CONTAMINATION) * len(X)))
X_synth, synth_kind = make_synthetic_anomalies(X, n_anomalies, random_state=RANDOM_STATE)

X_aug = pd.concat([X, X_synth], ignore_index=True)
y_aug = np.r_[np.zeros(len(X), dtype=int), np.ones(len(X_synth), dtype=int)]
anomaly_kind = np.r_[["real"] * len(X), synth_kind]

print(f"Reais: {len(X)} | Sintéticas: {len(X_synth)} ({y_aug.mean():.1%} do conjunto aumentado)")
display(X_synth.groupby(synth_kind).head(2))
""")
md(f"""
**O que observar:** são {SIN['n']} pedidos artificiais, {SIN['contextual']} contextuais e {SIN['extrema']} extremos. Na tabela, as linhas contextuais parecem pedidos comuns; só a **combinação** denuncia. As extremas têm um valor gritante, como R$ {br(SIN['ex_extrema']['valor_total'], 2)} com {int(SIN['ex_extrema']['itens'])} itens.
""")

# ------------------------------------------------------------------------------- 6
md("""
## 6. Pipeline de pré-processamento

O mesmo das aulas anteriores, **sem o *capping***: na detecção de anomalias os valores extremos são justamente o sinal procurado, e a winsorização os apagaria.

- **Nominais:** imputação pela moda + One-Hot (*dummy*); um canal novo, nunca visto, vira zeros (`handle_unknown="ignore"`)
- **Numéricas:** imputação pela mediana + `StandardScaler`
- **Cíclicas:** imputação pela mediana + `StandardScaler`
""")
code("""
preprocessor = ColumnTransformer([
    ("nominal", Pipeline([
        ("missing", SimpleImputer(strategy="most_frequent")),
        ("encoding", OneHotEncoder(sparse_output=False, drop="first", handle_unknown="ignore")),
    ]), nominal_columns),
    ("numeric", Pipeline([
        ("missing", SimpleImputer(strategy="median")),
        ("normalization", StandardScaler()),
    ]), numeric_columns),
    ("cyclical", Pipeline([
        ("missing", SimpleImputer(strategy="median")),
        ("normalization", StandardScaler()),
    ]), cyclical_columns),
])

X_check = preprocessor.fit_transform(X_aug)
print("Dimensão após o pré-processamento:", X_check.shape)
print("Valores faltantes residuais:", np.isnan(X_check).sum())
print("Colunas:", [c.split("__")[1] for c in preprocessor.get_feature_names_out()])
""")

# ------------------------------------------------------------------------------- 7
md("""
## 7. Detectores implementados à mão: Z-Score, IQR e Autoencoder

O scikit-learn já traz Isolation Forest, LOF, One-Class SVM e Elliptic Envelope. Os outros três seguem a mesma convenção de API, para conversar com o `GridSearchCV`:

- `score_samples`: maior = mais normal
- `decision_function`: negativo = anomalia
- `predict`: `-1` = anomalia, `1` = normal

Detalhes:

- **Z-Score:** anomalia se alguma coluna tiver |z| acima do limiar (3,0). Com `robust=True` usa o z-score modificado (mediana e MAD, limiar 3,5) da seção 3.1;
- **IQR (Tukey):** anomalia se alguma coluna cair fora de [Q1 − k·IQR, Q3 + k·IQR]. `aggregation="max"` ranqueia pela coluna mais distante; `"sum"` soma o excesso de todas;
- **Autoencoder:** um `MLPRegressor` (rede neural, *Multi-Layer Perceptron*, perceptron de várias camadas) treinado para **reconstruir a própria entrada** passando por uma camada estreita (o gargalo). Ele aprende a desenhar de memória o que é comum; o que é raro sai mal desenhado. O score de anomalia é o **erro de reconstrução**, e o limiar é o percentil `1 − contamination` desse erro no treino.
""")
code("""
class ZScoreDetector(BaseEstimator, OutlierMixin):
    def __init__(self, robust=False, threshold=None):
        self.robust = robust
        self.threshold = threshold

    def fit(self, X, y=None):
        X = np.asarray(X, dtype=float)
        if self.robust:   # z-score modificado: (x - mediana) / (1,4826 · MAD)
            self.center_ = np.median(X, axis=0)
            scale = 1.4826 * np.median(np.abs(X - self.center_), axis=0)
        else:
            self.center_ = X.mean(axis=0)
            scale = X.std(axis=0)
        fallback = X.std(axis=0)
        self.scale_ = np.where(scale > 0, scale, np.where(fallback > 0, fallback, 1.0))
        threshold = self.threshold if self.threshold is not None else (3.5 if self.robust else 3.0)
        self.offset_ = -threshold
        return self

    def score_samples(self, X):
        z = np.abs((np.asarray(X, dtype=float) - self.center_) / self.scale_)
        return -z.max(axis=1)

    def decision_function(self, X):
        return self.score_samples(X) - self.offset_

    def predict(self, X):
        return np.where(self.decision_function(X) < 0, -1, 1)


class IQRDetector(BaseEstimator, OutlierMixin):
    def __init__(self, k=1.5, aggregation="max"):
        self.k = k
        self.aggregation = aggregation

    def fit(self, X, y=None):
        X = np.asarray(X, dtype=float)
        self.q1_, self.q3_ = np.percentile(X, [25, 75], axis=0)
        iqr = self.q3_ - self.q1_
        fallback = X.std(axis=0)
        self.iqr_ = np.where(iqr > 0, iqr, np.where(fallback > 0, fallback, 1.0))
        self.offset_ = -self.k if self.aggregation == "max" else 0.0
        return self

    def score_samples(self, X):
        X = np.asarray(X, dtype=float)
        dist = np.maximum((self.q1_ - X) / self.iqr_, (X - self.q3_) / self.iqr_)
        dist = np.maximum(dist, 0)                          # distância além dos quartis, em IQRs
        if self.aggregation == "max":
            return -dist.max(axis=1)
        return -np.maximum(dist - self.k, 0).sum(axis=1)    # soma do excesso além das cercas

    def decision_function(self, X):
        return self.score_samples(X) - self.offset_

    def predict(self, X):
        return np.where(self.decision_function(X) < 0, -1, 1)


class AutoencoderDetector(BaseEstimator, OutlierMixin):
    def __init__(self, hidden_layer_sizes=(8,), activation="tanh", alpha=1e-4,
                 max_iter=2000, contamination=0.1, random_state=None):
        self.hidden_layer_sizes = hidden_layer_sizes
        self.activation = activation
        self.alpha = alpha
        self.max_iter = max_iter
        self.contamination = contamination
        self.random_state = random_state

    def fit(self, X, y=None):
        X = np.asarray(X, dtype=float)
        self.model_ = MLPRegressor(
            hidden_layer_sizes=self.hidden_layer_sizes, activation=self.activation,
            alpha=self.alpha, max_iter=self.max_iter, random_state=self.random_state,
        ).fit(X, X)                                         # aprende a reconstruir a entrada
        self.offset_ = np.percentile(self.score_samples(X), 100 * self.contamination)
        return self

    def score_samples(self, X):
        X = np.asarray(X, dtype=float)
        return -np.mean((X - self.model_.predict(X)) ** 2, axis=1)   # -erro de reconstrução

    def decision_function(self, X):
        return self.score_samples(X) - self.offset_

    def predict(self, X):
        return np.where(self.decision_function(X) < 0, -1, 1)
""")

# ------------------------------------------------------------------------------- 8
md("""
## 8. Validação: divisões e métricas

- `FullDataSplit`: treino = teste, usado no `GridSearchCV`. É a detecção não supervisionada clássica: o modelo é ajustado nos dados com as anomalias misturadas e pontua esses mesmos dados. O LOF sem `novelty` só funciona assim;
- `ResampleSplit`: 10 subamostras estratificadas de 80% (mantêm a proporção de anomalias) para medir a **estabilidade** de cada modelo.

Todo detector devolve um **score** (quanto maior, mais suspeito). Pense numa **fila de revisão**: os pedidos em ordem do score, do mais suspeito para o menos. As métricas, todas calculadas contra o rótulo sintético:

| Métrica | Pergunta | Faixa | O acaso dá |
|---|---|---|---|
| **ROC-AUC** (*Receiver Operating Characteristic - Area Under the Curve*, área sob a curva ROC) | sorteando um anômalo e um normal, o anômalo vem **antes** na fila? | 0 a 1, maior é melhor | 0,5 |
| **Average Precision** (precisão média, ≈ PR-AUC, área sob a curva precisão-revocação) | descendo a fila, a cada anômalo achado, que fração dos revisados até ali era anômala? Valoriza o **topo** da fila | 0 a 1, maior é melhor | a fração de anômalos (5%) |
| **F1** | com o **corte** do próprio modelo: a média harmônica da **precisão** (dos marcados, quantos eram anômalos) e da **revocação** (dos anômalos, quantos foram marcados) | 0 a 1, maior é melhor | perto de 0,05 |
| `flagged_ratio` | que fração o modelo marcou | informativo | deve ficar perto de 5% |

A Average Precision é o critério do `GridSearchCV`: com anomalias raras, a ROC-AUC fica otimista (é fácil pôr um anômalo à frente de um normal qualquer), e o que importa para a equipe é o **topo** da fila.

### 8.1 As métricas numa fila de 10 pedidos

Antes de usar as funções prontas, a conta à mão numa fila pequena: 3 pedidos anômalos (1) entre 10.
""")
code("""
fila = pd.DataFrame({"score": [9.1, 8.4, 7.7, 6.0, 5.2, 4.8, 3.3, 2.9, 2.0, 1.1],
                     "anomalo": [1, 0, 1, 0, 0, 1, 0, 0, 0, 0]})
fila["revisados"] = np.arange(1, 11)
fila["anômalos achados"] = fila["anomalo"].cumsum()
fila["precisão até aqui"] = fila["anômalos achados"] / fila["revisados"]
display(fila)

# ROC-AUC: em quantos pares (anômalo, normal) o anômalo tem score maior?
an, no = fila.loc[fila.anomalo == 1, "score"], fila.loc[fila.anomalo == 0, "score"]
pares = [(a > n) for a in an for n in no]
print(f"ROC-AUC à mão: {sum(pares)} de {len(pares)} pares = {np.mean(pares):.3f} | sklearn: {roc_auc_score(fila.anomalo, fila.score):.3f}")

# Average Precision: média da precisão nas posições onde aparece um anômalo
ap_mao = fila.loc[fila.anomalo == 1, "precisão até aqui"].mean()
print(f"Average Precision à mão: {ap_mao:.3f} | sklearn: {average_precision_score(fila.anomalo, fila.score):.3f}")

# F1 com o corte nos 3 primeiros da fila
marcado = fila["revisados"] <= 3
precisao = fila.loc[marcado, "anomalo"].mean()
revocacao = fila.loc[marcado, "anomalo"].sum() / fila["anomalo"].sum()
print(f"Corte nos 3 primeiros: precisão = {precisao:.3f}, revocação = {revocacao:.3f}, "
      f"F1 = {2 * precisao * revocacao / (precisao + revocacao):.3f} | sklearn: {f1_score(fila.anomalo, marcado):.3f}")
""")
md("""
**O que observar:** na ROC-AUC, 17 dos 21 pares põem o anômalo na frente (0,810). Na Average Precision, os anômalos aparecem nas posições 1, 3 e 6, com precisão de 1, 0,667 e 0,5 até ali: a média é 0,722. Com o corte nos 3 primeiros, a precisão é 0,667 e a revocação também (achou 2 dos 3): F1 = 0,667. Agora as mesmas contas, prontas para o `GridSearchCV`:
""")
code("""
class FullDataSplit:
    # Um único "fold" com treino == teste (usado no GridSearchCV)
    def split(self, X, y=None, groups=None):
        idx = np.arange(len(X))
        yield idx, idx

    def get_n_splits(self, X=None, y=None, groups=None):
        return 1


class ResampleSplit:
    # N subamostras estratificadas; cada uma é treino e teste ao mesmo tempo (mede estabilidade)
    def __init__(self, n_splits=10, frac=0.8, random_state=None):
        self.n_splits = n_splits
        self.frac = frac
        self.random_state = random_state

    def split(self, X, y=None, groups=None):
        rng = np.random.RandomState(self.random_state)
        strata = np.zeros(len(X)) if y is None else np.asarray(y)
        for _ in range(self.n_splits):
            idx = np.concatenate([
                rng.choice(np.where(strata == s)[0], int(self.frac * (strata == s).sum()), replace=False)
                for s in np.unique(strata)
            ])
            idx = np.sort(idx)
            yield idx, idx

    def get_n_splits(self, X=None, y=None, groups=None):
        return self.n_splits


def _unwrap(estimator, X):
    # Funciona para o modelo puro (dentro do GridSearch) e para o Pipeline completo
    if isinstance(estimator, Pipeline):
        X = estimator[:-1].transform(X)
        estimator = estimator[-1]
    if isinstance(estimator, GridSearchCV):
        estimator = estimator.best_estimator_
    return estimator, np.asarray(X, dtype=float)


def get_anomaly_scores(estimator, X):
    # Retorna (score de anomalia: maior = mais anômalo, marcação do modelo: True = anomalia)
    est, X = _unwrap(estimator, X)
    if hasattr(est, "score_samples"):
        normality = est.score_samples(X)
        flagged = est.predict(X) == -1
    else:   # LOF sem novelty: só pontua os próprios dados de treino (treino == teste)
        normality = est.negative_outlier_factor_
        flagged = normality < est.offset_
    return -normality, flagged


def make_anomaly_scorer(metric, use_flags=False):
    def scorer(estimator, X, y):
        if len(np.unique(y)) < 2:
            return np.nan
        scores, flagged = get_anomaly_scores(estimator, X)
        return metric(y, flagged) if use_flags else metric(y, scores)
    return scorer


def flagged_ratio_scorer(estimator, X, y=None):
    _, flagged = get_anomaly_scores(estimator, X)
    return flagged.mean()


scoring = make_anomaly_scorer(average_precision_score)    # critério do GridSearch
metrics = {
    "roc_auc": make_anomaly_scorer(roc_auc_score),
    "average_precision": make_anomaly_scorer(average_precision_score),
    "f1": make_anomaly_scorer(f1_score, use_flags=True),
    "flagged_ratio": flagged_ratio_scorer,
}
""")

# ------------------------------------------------------------------------------- 9
md("""
## 9. Modelos e hiperparâmetros

| Detector | Ideia | Hiperparâmetros da grade |
|---|---|---|
| **Isolation Forest** (floresta de isolamento) | quantos cortes aleatórios até isolar o pedido (seção 4) | `n_estimators` (árvores), `max_samples` (pedidos por árvore), `max_features` (colunas por árvore) |
| **LOF** (*Local Outlier Factor*, fator local de anomalia) | compara a densidade em volta do pedido com a densidade em volta dos seus vizinhos: mora num lugar mais vazio que os vizinhos? | `n_neighbors` (k vizinhos), `metric` (euclidiana ou Manhattan) |
| **One-Class SVM** (*Support Vector Machine* de uma classe, máquina de vetores de suporte) | desenha uma fronteira flexível em volta dos normais | `nu` (ν: fração máxima que pode ficar fora), `gamma` (γ: quão curva é a fronteira, kernel RBF) |
| **Elliptic Envelope** (envelope elíptico) | uma elipse robusta em volta dos normais; distância de Mahalanobis (seção 3.2) | `support_fraction` (fração do miolo usada para estimar a elipse) |
| **Autoencoder** | erro ao reconstruir o pedido passando pelo gargalo | `hidden_layer_sizes` (camadas), `activation` (função de ativação), `alpha` (regularização) |
| **Z-Score** | a coluna com maior \\|z\\| | `robust` (clássico ou mediana e MAD) |
| **IQR (Tukey)** | a distância além das cercas | `aggregation` (a coluna pior ou a soma) |

**RBF** = *Radial Basis Function*, função de base radial: a semelhança cai com a distância.
""")
code("""
models = [
    ("Isolation Forest", IsolationForest(contamination=CONTAMINATION, random_state=RANDOM_STATE), {
        "n_estimators": [100, 300],
        "max_samples": ["auto", 0.5, 1.0],
        "max_features": [0.5, 1.0],
    }),
    ("Local Outlier Factor (LOF)", LocalOutlierFactor(contamination=CONTAMINATION), {
        "n_neighbors": [5, 10, 20, 35, 50],
        "metric": ["euclidean", "manhattan"],
    }),
    ("One-Class SVM", OneClassSVM(kernel="rbf"), {
        "nu": [0.02, 0.05, 0.1],
        "gamma": ["scale", 0.01, 0.05, 0.1],
    }),
    ("Elliptic Envelope", EllipticEnvelope(contamination=CONTAMINATION, random_state=RANDOM_STATE), {
        "support_fraction": [None, 0.7, 0.9],
    }),
    ("Autoencoder", AutoencoderDetector(contamination=CONTAMINATION, random_state=RANDOM_STATE), {
        "hidden_layer_sizes": [(4,), (8,), (8, 4, 8), (12, 6, 12)],
        "activation": ["relu", "tanh"],
        "alpha": [1e-4, 1e-2],
    }),
    ("Z-Score", ZScoreDetector(), {
        "robust": [False, True],
    }),
    ("IQR (Tukey)", IQRDetector(), {
        "k": [1.5],
        "aggregation": ["max", "sum"],
    }),
]
""")

# ------------------------------------------------------------------------------- 10
md("""
## 10. Análise comparativa

Para cada modelo, o `GridSearchCV` escolhe os hiperparâmetros pela Average Precision e o `cross_validate` repete o processo em `N_SPLITS` subamostras do conjunto aumentado. Leva cerca de dois minutos no Colab; o Autoencoder é o mais lento.
""")
code("""
results = pd.DataFrame({})
cv_grid_search = FullDataSplit()
cv_comparative = ResampleSplit(n_splits=N_SPLITS, frac=SAMPLE_FRAC, random_state=RANDOM_STATE)

for model_name, model_object, model_parameters in models:
    display(Markdown(f"<br>running **{model_name}**... "))

    model_grid_search = GridSearchCV(
        estimator=model_object,
        param_grid=model_parameters,
        scoring=scoring,
        n_jobs=-1,
        cv=cv_grid_search,
        error_score=0.0,           # configuração que falhar não derruba o experimento
    )

    approach = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("model", model_grid_search),
    ])

    scores = cross_validate(
        estimator=approach,
        X=X_aug,
        y=y_aug,                   # usado só pelas métricas; os detectores ignoram o rótulo
        cv=cv_comparative,
        n_jobs=-1,
        scoring=metrics,
    )

    scores_df = pd.DataFrame(scores)
    scores_df["model_name"] = model_name
    results = pd.concat([results, scores_df], ignore_index=True)
    display(scores_df.drop(columns=["model_name"]).agg(["mean", "std"]))
""")

# ------------------------------------------------------------------------------- 11
md("""
## 11. Resultados gerais e modelo vencedor

O vencedor é o modelo com mais vitórias nas três métricas de qualidade; o desempate é pela Average Precision.
""")
code("""
quality = ["test_roc_auc", "test_average_precision", "test_f1"]

results_summary = results.groupby("model_name").agg(["mean", "std"]).T

def highlight_best(row):
    metric, stat = row.name
    if stat != "mean":
        return [""] * len(row)
    if metric in ("fit_time", "score_time"):
        best = row.min()
    elif metric in quality:
        best = row.max()
    else:
        return [""] * len(row)    # flagged_ratio é informativo
    return ["color:white;background-color:gray;font-weight:bold" if v == best else "" for v in row]

display(Markdown("#### **Resultados Gerais**"))
display(
    results_summary.style
    .apply(highlight_best, axis=1)
    .format("{:.4f}")
    .set_table_styles([{"selector": "td", "props": "text-align: center;"}])
)

# Vencedor: mais vitórias nas métricas de qualidade; desempate pela Average Precision
means = results.groupby("model_name")[quality].mean()
ranking = (means.assign(vitorias=(means == means.max()).sum(axis=1))
                .sort_values(["vitorias", "test_average_precision"], ascending=False))
display(ranking.round(3))

winner = ranking.index[0]
display(Markdown(f"### O modelo vencedor é o: **{winner}**"))
""")
code("""
fig, eixos = plt.subplots(1, 3, figsize=(20, 4.5), sharey=True)
ordem = ranking.index[::-1]
for ax, coluna, titulo in zip(eixos, quality, ["ROC-AUC", "Average Precision", "F1"]):
    medias = results.groupby("model_name")[coluna].mean().loc[ordem]
    desvios = results.groupby("model_name")[coluna].std().loc[ordem]
    ax.barh(ordem, medias, xerr=desvios, color=[CIANO if m == medias.idxmax() else AZUL for m in ordem], edgecolor=TINTA)
    ax.set_title(f"{titulo} (média de {N_SPLITS} subamostras)")
    ax.set_xlim(0, 1)
plt.show()
""")
r_ = RES
md(f"""
**O que observar:**

- o **Elliptic Envelope** vence com 2 vitórias: a maior ROC-AUC ({br(r_['Elliptic Envelope']['roc_auc'], 3)}) e o maior F1 ({br(r_['Elliptic Envelope']['f1'], 3)}). O **Autoencoder** leva a Average Precision ({br(r_['Autoencoder']['ap'], 3)} contra {br(r_['Elliptic Envelope']['ap'], 3)}), uma diferença menor que o desvio entre as subamostras (± {br(r_['Autoencoder']['ap_sd'], 3)}): empate técnico nessa métrica;
- o **LOF** vem logo atrás (ROC-AUC de {br(r_['Local Outlier Factor (LOF)']['roc_auc'], 3)}). O **Isolation Forest**, famoso, fica atrás aqui (AP de {br(r_['Isolation Forest']['ap'], 3)}): ele corta uma coluna por vez e tem dificuldade com as anomalias **contextuais**, que só aparecem na combinação;
- os métodos de uma coluna por vez marcam gente demais: o **Z-Score** marca {pct(r_['Z-Score']['marcados'])} e o **IQR** {pct(r_['IQR (Tukey)']['marcados'])} dos pedidos (o alvo era 5%), e o F1 deles despenca ({br(r_['Z-Score']['f1'], 3)} e {br(r_['IQR (Tukey)']['f1'], 3)}). É a seção 1.4 de novo;
- as notas parecem baixas (AP perto de 0,58), mas lembre: o acaso daria 0,05, e as fraudes reais da base contam como "normais" no rótulo. A estimativa é **conservadora**.
""")

# ------------------------------------------------------------------------------- 12
md("""
## 12. Ajuste final do modelo vencedor

1. O `GridSearchCV` escolhe os hiperparâmetros no conjunto aumentado, que tem as anomalias sintéticas.
2. Com esses hiperparâmetros, o modelo é reajustado **só nos pedidos reais** para apontar os atípicos.
""")
code("""
model_name, model_object, model_parameters = [m for m in models if m[0] == winner][0]

# 1) Escolha dos hiperparâmetros no conjunto aumentado
tuning = Pipeline([
    ("preprocessor", preprocessor),
    ("model", GridSearchCV(
        estimator=model_object,
        param_grid=model_parameters,
        scoring=scoring,
        n_jobs=-1,
        cv=FullDataSplit(),
        error_score=0.0,
    )),
])
tuning.fit(X_aug, y_aug)
best_params = tuning[-1].best_params_
display(Markdown(f"*Hiperparâmetros do modelo:* {best_params}"))

scores_aug, flagged_aug = get_anomaly_scores(tuning, X_aug)
print(f"Conjunto aumentado -> ROC-AUC: {roc_auc_score(y_aug, scores_aug):.3f} | "
      f"AP: {average_precision_score(y_aug, scores_aug):.3f} | F1: {f1_score(y_aug, flagged_aug):.3f}")
display(Markdown("#### **Fração marcada como anomalia, por tipo de pedido**"))
display(pd.Series(flagged_aug, name="fração marcada").groupby(anomaly_kind).agg(["mean", "size"]).round(3))

# 2) Reajuste só com os pedidos reais
approach = Pipeline([
    ("preprocessor", clone(preprocessor)),
    ("model", clone(model_object).set_params(**best_params)),
])
approach.fit(X)

best = approach[-1]
X_t = approach[0].transform(X)
anomaly_score, is_anomaly = get_anomaly_scores(approach, X)
print(f"Anomalias apontadas nos pedidos reais: {is_anomaly.sum()} de {len(X)} ({is_anomaly.mean():.1%})")
""")
code("""
contestado = (y == "Sim").to_numpy()
display(Markdown("#### **E os pedidos contestados?** (a coluna que o modelo não viu)"))
display(pd.DataFrame({
    "pedidos": [is_anomaly.sum(), (~is_anomaly).sum()],
    "contestados": [contestado[is_anomaly].sum(), contestado[~is_anomaly].sum()],
    "% contestados": [contestado[is_anomaly].mean() * 100, contestado[~is_anomaly].mean() * 100],
}, index=["marcados como anomalia", "normais"]).round(2))
""")
pt = AUG["por_tipo"]
md(f"""
**O que observar:**

- com `support_fraction = {AUG['params']['support_fraction']}`, a elipse é estimada com 70% do miolo dos dados, longe dos estranhos;
- no conjunto aumentado, ele marca {pct(pt['extrema'], 0)} das anomalias **extremas**, {pct(pt['contextual'], 0)} das **contextuais** e só {pct(pt['real'], 1)} dos pedidos reais. As contextuais são as difíceis: cada valor é plausível;
- nos pedidos reais, o modelo aponta {FIN['marcados']} pedidos (5%). **{FIN['contestados_marcados']} deles foram contestados ({pct(FIN['taxa_anomalia'], 0)})**, contra {pct(FIN['taxa_normal'], 1)} entre os normais: **{br(FIN['taxa_anomalia'] / FIN['taxa_normal'], 0)} vezes mais**. O modelo nunca viu a coluna `contestado`, e mesmo assim os pedidos que ele aponta concentram as reclamações. É a melhor evidência de que ele está achando algo real.
""")

# ------------------------------------------------------------------------------- 13
md("""
## 13. Perfil e visualização das anomalias

Comparação do perfil entre anomalias e normais (medianas, que não se assustam com os extremos), os 10 pedidos mais atípicos (com a coluna que mais se desvia), a projeção 2D via PCA (*Principal Component Analysis*, análise de componentes principais) e a distribuição do score.
""")
code("""
df_anom = df_raw.assign(anomaly_score=anomaly_score,
                        anomaly=np.where(is_anomaly, "Anomalia", "Normal"),
                        madrugada=hora < 6)

profile = df_anom.groupby("anomaly").agg(
    n=("pedido_id", "size"),
    contestado=("contestado", lambda s: (s == "Sim").mean()),
    madrugada=("madrugada", "mean"),
    credito=("forma_pagamento", lambda s: (s == "Crédito").mean()),
    **{c: (c, "median") for c in numeric_columns},
)
display(Markdown("#### **Perfil: anomalias x normais** (taxas e medianas)"))
display(profile.T.round(2))

# Variável mais atípica de cada pedido: maior |z| entre as numéricas e cíclicas padronizadas
feature_names = approach[0].get_feature_names_out()
abs_z = (pd.DataFrame(np.abs(X_t), columns=feature_names, index=df.index)
           .filter(regex="^(numeric|cyclical)__"))
top = df_anom["anomaly_score"].nlargest(10).index
display(Markdown("#### **10 pedidos mais atípicos**"))
display(df_raw.loc[top].assign(
    anomaly_score=df_anom.loc[top, "anomaly_score"].round(1),
    variavel_mais_atipica=abs_z.loc[top].idxmax(axis=1).str.split("__").str[1],
))
""")
code("""
coords = PCA(n_components=2, random_state=RANDOM_STATE).fit_transform(X_t)

fig, axes = plt.subplots(1, 3, figsize=(21, 5))
sc = axes[0].scatter(coords[:, 0], coords[:, 1], c=np.log10(anomaly_score), cmap="viridis", s=14)
axes[0].scatter(coords[is_anomaly, 0], coords[is_anomaly, 1], facecolors="none",
                edgecolors="red", s=60, label="Anomalia")
plt.colorbar(sc, ax=axes[0], label="log10 do score de anomalia")
axes[0].legend()
axes[0].set_title(f"{winner}: projeção 2D (PCA)")
axes[0].set_xlabel("PC1")
axes[0].set_ylabel("PC2")

axes[1].hist(np.log10(anomaly_score), bins=40, color=AZUL)
axes[1].axvline(np.log10(anomaly_score[is_anomaly].min()), color="red", ls="--", label="Limiar")
axes[1].legend()
axes[1].set_title("Distribuição do score de anomalia")
axes[1].set_xlabel("log10 do score (maior = mais anômalo)")

taxa = df_anom.groupby("anomaly")["contestado"].apply(lambda s: (s == "Sim").mean() * 100)
axes[2].bar(taxa.index, taxa.values, color=[LARANJA, AZUL])
axes[2].set_title("% de pedidos contestados: anomalias x normais")
plt.tight_layout()
plt.show()
""")
an_, no_ = PF["Anomalia"], PF["Normal"]
tp = R["top"]
md(f"""
**O que observar:**

- os pedidos apontados têm **{pct(an_['contestado'], 0)} de contestação** (normais: {pct(no_['contestado'], 1)}), {pct(an_['madrugada'], 0)} feitos na madrugada (normais: {pct(no_['madrugada'], 1)}) e mediana de R$ {br(an_['valor_total'], 2)} (normais: R$ {br(no_['valor_total'], 2)});
- os 4 primeiros do ranking são os **erros de digitação** (R$ {br(tp[0]['valor'], 2)}, R$ {br(tp[1]['valor'], 2)}...): anomalia não é sinônimo de fraude, e um valor 10 vezes maior também precisa de revisão;
- logo depois vêm os pedidos com cara de fraude: conta com 0 a 3 dias, madrugada, 30 km da loja, 4 a 6 tentativas de pagamento. A maioria foi contestada semanas depois;
- nem toda anomalia é problema: o modelo também aponta compras do mês muito grandes, legítimas. Por isso o resultado é uma **fila de revisão** para a equipe, não um bloqueio automático;
- o score (a distância de Mahalanobis ao quadrado) vai de {br(R['hist_bordas'][0], 1)} a mais de 12 mil, por isso os gráficos usam log10.
""")

# ------------------------------------------------------------------------------- 14
md("""
## 14. Persistência do modelo

O pipeline salvo pontua pedidos novos: `predict` retorna `-1` (anomalia) ou `1` (normal), e `-score_samples` dá o score de anomalia. Se o vencedor for o LOF, ele é reajustado com `novelty=True`, já que sem isso não pontua dados novos. Ao carregar o arquivo em outro notebook, defina antes as classes `ZScoreDetector`, `IQRDetector` e `AutoencoderDetector`.

No Colab, o arquivo fica na pasta da sessão (o ícone de pasta, à esquerda).
""")
code("""
if not hasattr(best, "predict"):
    # LOF sem novelty não pontua pedidos novos: reajusta com novelty=True
    best.set_params(novelty=True).fit(X_t)
    print(f"{winner}: o modelo salvo usa novelty=True para pontuar pedidos novos.")

arquivo_modelo = "modelo_anomalias_pedidos.joblib"
joblib.dump(approach, arquivo_modelo)

modelo_carregado = joblib.load(arquivo_modelo)
novos_raw = pd.read_csv("../Datasets/pedidos_app_supermercado_novos_2025.csv")
novos = novos_raw.copy()
hm = novos["hora_pedido"].str.split(":", expand=True).astype(int)
h = hm[0] + hm[1] / 60
novos["hora_sin"] = np.sin(2 * np.pi * h / 24)
novos["hora_cos"] = np.cos(2 * np.pi * h / 24)
novos = novos.drop(columns=["pedido_id", "hora_pedido"])

score_novos = -modelo_carregado.score_samples(novos)
novos_raw["score"] = score_novos.round(1)
novos_raw["resultado"] = np.where(modelo_carregado.predict(novos) == -1, "ANOMALIA: revisar", "normal")
print(f"limiar (score do último marcado na base): {anomaly_score[is_anomaly].min():.1f}")
novos_raw
""")
nv = R["novos"]
md(f"""
**O que observar:** o {nv[0]['pedido_id']} (reposição de manhã, Pix, conta antiga), o {nv[1]['pedido_id']} (compra do mês) e o {nv[3]['pedido_id']} (oferta pelo WhatsApp) passam como normais. O **{nv[2]['pedido_id']}** (3h17, conta criada hoje, 29,5 km, 5 tentativas, sessão de 48 segundos) e o **{nv[4]['pedido_id']}** (2h48, conta de 1 dia, 4 tentativas) vão para a fila de revisão. O modelo não treinou de novo: só carregou o arquivo e mediu a distância de cada pedido até a elipse.
""")

md("""
## Resumo

| Etapa | Pergunta | Código |
|---|---|---|
| Obtenção | o que tem na base? | `read_csv`, mapa de tipos, `isna().sum()`, IQR por coluna |
| Padronizar | como a hora entra? | seno e cosseno do ângulo no relógio de 24 h |
| Estatística à mão | por que uma coluna por vez falha? | Z-Score clássico e robusto, `EllipticEnvelope` e Mahalanobis |
| Isolation Forest à mão | o que é isolar? | cortes aleatórios até o pedido ficar sozinho; média de muitas árvores |
| Anomalias sintéticas | como avaliar sem rótulo? | `make_synthetic_anomalies`: contextuais e extremas |
| Preparação | como as colunas entram? | `ColumnTransformer` com `SimpleImputer`, `OneHotEncoder` e `StandardScaler`, sem *capping* |
| Comparação | qual detector serve aqui? | 7 detectores, `GridSearchCV` pela Average Precision, `cross_validate` em 10 subamostras |
| Vencedor | e nos pedidos reais? | reajuste só nos reais; conferência com `contestado` |
| Uso | e um pedido novo? | `Pipeline`, `joblib.dump`, `joblib.load`, `predict` e `score_samples` |

**Para praticar:**

1. Mude `CONTAMINATION` para 0,02 e para 0,10: o vencedor muda? Quantos contestados entram na fila de revisão em cada caso?
2. Tire a `hora_pedido` (as duas colunas cíclicas) da detecção: o que acontece com a taxa de contestados entre as anomalias?
3. Reajuste o **LOF** com os melhores hiperparâmetros dele e compare os 100 pedidos que ele aponta com os 100 do Elliptic Envelope: quantos são os mesmos?
4. Corrija os 6 erros de digitação do `valor_total` (divida por 10) e rode a seção 12 de novo: quem entra no lugar deles no top 10?
""")


def main():
    nb = nbf.v4.new_notebook()
    nb.cells = CELLS
    nb.metadata = {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                   "language_info": {"name": "python", "version": "3.11.9"}}
    if "--executar" in sys.argv:
        from nbclient import NotebookClient
        cwd = os.path.dirname(SAIDA)
        NotebookClient(nb, timeout=1800, kernel_name="python3", resources={"metadata": {"path": cwd}}).execute()
    nbf.write(nb, SAIDA)
    print("notebook:", SAIDA, len(CELLS), "células")


if __name__ == "__main__":
    main()
