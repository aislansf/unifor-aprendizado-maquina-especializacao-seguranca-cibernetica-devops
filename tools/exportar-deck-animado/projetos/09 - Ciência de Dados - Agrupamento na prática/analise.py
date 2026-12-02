"""Números do deck 09 (Agrupamento na prática), calculados com a base da aula.

Tudo o que aparece nos slides sai daqui (as mesmas contas do notebook 09):
    python analise.py            -> imprime o resumo e grava analise.json
O gerador de slides (gerar_slides.py) importa `calcular()`.
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.cluster import DBSCAN, AgglomerativeClustering, KMeans
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import calinski_harabasz_score, davies_bouldin_score, silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
BASE = os.path.join(RAIZ, "Datasets", "clientes_supermercado_segmentos_2025.csv")
NOVOS = os.path.join(RAIZ, "Datasets", "clientes_supermercado_segmentos_novos_2025.csv")

COMPORTAMENTO = ["visitas_mes", "ticket_medio", "dias_ultima_compra", "pct_promocao"]


class Capping(BaseEstimator, TransformerMixin):
    def __init__(self, inferior=1, superior=99):
        self.inferior = inferior
        self.superior = superior

    def fit(self, X, y=None):
        self.limites_ = np.nanpercentile(X, [self.inferior, self.superior], axis=0)
        return self

    def transform(self, X):
        return np.clip(X, self.limites_[0], self.limites_[1])


def preprocessador():
    return ColumnTransformer([
        ("comportamento", Pipeline([
            ("lacunas", SimpleImputer(strategy="median")),
            ("capping", Capping()),
            ("escala", StandardScaler()),
        ]), COMPORTAMENTO),
    ])


def kmeans_a_mao(X, centros, max_iter=30):
    """K-means passo a passo: devolve centróides, grupos e inércia de cada etapa."""
    hist = []
    for it in range(max_iter):
        d = ((X[:, None, :] - centros[None, :, :]) ** 2).sum(axis=2)
        grupo = d.argmin(axis=1)
        inercia = d[np.arange(len(X)), grupo].sum()
        hist.append({"centros": centros.copy(), "grupo": grupo.copy(), "inercia": float(inercia)})
        novos = np.array([X[grupo == k].mean(axis=0) if (grupo == k).any() else centros[k] for k in range(len(centros))])
        if np.allclose(novos, centros):
            break
        centros = novos
    return hist


def calcular():
    df = pd.read_csv(BASE)
    r = {"n": len(df)}
    r["lacunas"] = {k: int(v) for k, v in df.isna().sum().items() if v > 0}
    r["com_lacuna"] = int(df.isna().any(axis=1).sum())
    r["com_lacuna_comp"] = int(df[COMPORTAMENTO].isna().any(axis=1).sum())
    r["ticket_top"] = df["ticket_medio"].sort_values(ascending=False).head(10).round(2).tolist()
    r["descr"] = df[COMPORTAMENTO].describe().round(2).to_dict()

    pre = preprocessador()
    Xs = pre.fit_transform(df)
    cap = pre.named_transformers_["comportamento"]["capping"].limites_
    r["capping_ticket"] = [float(cap[0][1]), float(cap[1][1])]
    esc = pre.named_transformers_["comportamento"]["escala"]
    r["escala_media"] = dict(zip(COMPORTAMENTO, esc.mean_.round(3).tolist()))
    r["escala_desvio"] = dict(zip(COMPORTAMENTO, esc.scale_.round(3).tolist()))

    # ---------------------------------------------------------------- quantos grupos?
    ks = list(range(2, 9))
    inercia, silh, db, ch = [], [], [], []
    for k in ks:
        km = KMeans(n_clusters=k, n_init=10, random_state=42).fit(Xs)
        inercia.append(float(km.inertia_))
        silh.append(float(silhouette_score(Xs, km.labels_)))
        db.append(float(davies_bouldin_score(Xs, km.labels_)))
        ch.append(float(calinski_harabasz_score(Xs, km.labels_)))
    r["ks"], r["inercia"], r["silhueta"], r["db"], r["ch"] = ks, inercia, silh, db, ch

    # ---------------------------------------------------------------- os três algoritmos
    km = KMeans(n_clusters=4, n_init=10, random_state=42).fit(Xs)
    ag = AgglomerativeClustering(n_clusters=4, linkage="ward").fit(Xs)
    dbs = DBSCAN(eps=0.5, min_samples=10).fit(Xs)
    alg = {}
    for nome, rot in [("K-means", km.labels_), ("Hierárquico (Ward)", ag.labels_), ("DBSCAN", dbs.labels_)]:
        dentro = rot >= 0
        ng = len(set(rot[dentro]))
        alg[nome] = {
            "grupos": ng,
            "ruido": int((~dentro).sum()),
            "silhueta": float(silhouette_score(Xs[dentro], rot[dentro])) if ng > 1 else None,
            "db": float(davies_bouldin_score(Xs[dentro], rot[dentro])) if ng > 1 else None,
            "tamanhos": sorted([int((rot == g).sum()) for g in set(rot[dentro])], reverse=True),
        }
    r["algoritmos"] = alg
    r["concordancia_km_ag"] = float(pd.crosstab(km.labels_, ag.labels_).max(axis=1).sum() / len(df))

    # ---------------------------------------------------------------- perfis
    df["grupo"] = km.labels_
    perf = df.groupby("grupo").agg(
        clientes=("cliente_id", "size"),
        visitas_mes=("visitas_mes", "mean"),
        ticket_medio=("ticket_medio", "median"),
        dias_ultima_compra=("dias_ultima_compra", "mean"),
        pct_promocao=("pct_promocao", "mean"),
        idade=("idade", "mean"),
        renda_mensal=("renda_mensal", "median"),
        tamanho_familia=("tamanho_familia", "mean"),
        distancia_km=("distancia_km", "median"),
    )
    perf["gasto_mes"] = df.assign(g=df["visitas_mes"] * df["ticket_medio"]).groupby("grupo")["g"].median()
    perf["canal_app"] = df.assign(a=df["canal"].eq("App")).groupby("grupo")["a"].mean()
    perf["canal_top"] = df.groupby("grupo")["canal"].agg(lambda s: s.value_counts().index[0])

    def nome_do_grupo(p):
        if p["dias_ultima_compra"] > 25:
            return "sumindo"
        if p["pct_promocao"] > 40:
            return "caçador de ofertas"
        if p["visitas_mes"] > 9:
            return "dia a dia"
        return "compra do mês"

    perf["nome"] = perf.apply(nome_do_grupo, axis=1)
    r["perfis"] = perf.round(2).reset_index().to_dict(orient="records")
    nomes = perf["nome"].to_dict()

    # ---------------------------------------------------------------- mapa 2D (PCA)
    pca = PCA(n_components=2, random_state=42).fit(Xs)
    Z = pca.transform(Xs)
    r["pca_var"] = pca.explained_variance_ratio_.round(3).tolist()
    r["pca_comp"] = pca.components_.round(3).tolist()
    amostra = np.random.default_rng(1).choice(len(df), 500, replace=False)
    r["pca_pontos"] = [[round(float(Z[i, 0]), 3), round(float(Z[i, 1]), 3), int(km.labels_[i])] for i in amostra]
    r["pca_centros"] = pca.transform(km.cluster_centers_).round(3).tolist()

    # ---------------------------------------------------------------- clientes novos
    pipe = Pipeline([("preprocessador", preprocessador()), ("modelo", KMeans(n_clusters=4, n_init=10, random_state=42))])
    pipe.fit(df.drop(columns=["grupo"]))
    mapa = {}
    for g_pipe in range(4):   # o pipeline refeito pode numerar os grupos em outra ordem: casa pelos centros
        c = pipe["modelo"].cluster_centers_[g_pipe]
        mapa[g_pipe] = int(np.argmin(((km.cluster_centers_ - c) ** 2).sum(axis=1)))
    nv = pd.read_csv(NOVOS)
    gp = pipe.predict(nv)
    dist = pipe["modelo"].transform(pipe["preprocessador"].transform(nv))
    r["novos"] = [{**{k: (v.item() if hasattr(v, "item") else v) for k, v in nv.iloc[i].items()},
                   "grupo": mapa[int(gp[i])], "nome": nomes[mapa[int(gp[i])]],
                   "distancia_centro": round(float(dist[i].min()), 2)} for i in range(len(nv))]

    # ---------------------------------------------------------------- K-means à mão (2 variáveis)
    rng = np.random.default_rng(45)   # sorteio dos 4 centróides iniciais
    am = df.dropna(subset=["ticket_medio"]).sample(80, random_state=3)
    am = am[am["ticket_medio"] < 900]
    X2 = am[["visitas_mes", "ticket_medio"]].to_numpy(float)
    mu, sd = X2.mean(axis=0), X2.std(axis=0)
    X2s = (X2 - mu) / sd
    ini = X2s[rng.choice(len(X2s), 4, replace=False)]
    hist = kmeans_a_mao(X2s, ini)
    r["mao"] = {
        "pontos": X2.round(2).tolist(), "media": mu.round(3).tolist(), "desvio": sd.round(3).tolist(),
        "hist": [{"centros": (h["centros"] * sd + mu).round(2).tolist(), "grupo": h["grupo"].tolist(), "inercia": round(h["inercia"], 2)} for h in hist],
    }

    # ---------------------------------------------------------------- escala: três clientes
    A, B, C = np.array([2, 450.0]), np.array([14, 440.0]), np.array([2, 300.0])
    # média e desvio da base bruta (ddof=0, o mesmo do StandardScaler), como na seção 2 do notebook
    bruto = df[["visitas_mes", "ticket_medio"]]
    r["bruto_media"] = bruto.mean().round(3).to_dict()
    r["bruto_desvio"] = bruto.std(ddof=0).round(3).to_dict()
    dsd = bruto.std(ddof=0).to_numpy()
    r["escala_ex"] = {
        "AB_bruto": float(np.linalg.norm(A - B)), "AC_bruto": float(np.linalg.norm(A - C)),
        "AB_pad": float(np.linalg.norm((A - B) / dsd)), "AC_pad": float(np.linalg.norm((A - C) / dsd)),
    }

    # ---------------------------------------------------------------- hierárquico: 10 clientes
    h10 = df.dropna(subset=["ticket_medio"]).groupby("grupo").sample(3, random_state=5).head(10)
    H = pre.transform(h10)[:, :2]   # visitas e ticket padronizados
    Lk = linkage(H, method="ward")
    r["hier"] = {"pontos": H.round(3).tolist(), "grupos": h10["grupo"].tolist(),
                 "visitas": h10["visitas_mes"].tolist(), "ticket": h10["ticket_medio"].round(0).tolist(),
                 "linkage": Lk.round(3).tolist()}

    # ---------------------------------------------------------------- DBSCAN x K-means: formas curvas
    rng = np.random.default_rng(11)
    t1 = rng.uniform(0.15, 0.85, 90) * np.pi
    t2 = rng.uniform(0.15, 0.85, 90) * np.pi
    lua1 = np.c_[np.cos(t1), np.sin(t1)] + rng.normal(0, 0.07, (90, 2))
    lua2 = np.c_[1 - np.cos(t2), 0.45 - np.sin(t2)] + rng.normal(0, 0.07, (90, 2))
    ruido = np.c_[rng.uniform(-1.2, 2.2, 10), rng.uniform(-0.8, 1.3, 10)]
    M = np.vstack([lua1, lua2, ruido])
    km2 = KMeans(n_clusters=2, n_init=10, random_state=42).fit(M)
    db2 = DBSCAN(eps=0.2, min_samples=5).fit(M)
    core = np.zeros(len(M), bool)
    core[db2.core_sample_indices_] = True
    r["luas"] = {"pontos": M.round(3).tolist(), "km": km2.labels_.tolist(), "db": db2.labels_.tolist(), "core": core.tolist(),
                 "verdade": [0] * 90 + [1] * 90 + [-1] * 10, "eps": 0.2, "min_samples": 5,
                 "db_grupos": int(len(set(db2.labels_)) - (1 if -1 in db2.labels_ else 0)),
                 "db_ruido": int((db2.labels_ == -1).sum())}
    return r


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    r = calcular()
    json.dump(r, open(os.path.join(AQUI, "analise.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k in ["n", "lacunas", "com_lacuna", "ticket_top", "capping_ticket", "escala_media", "escala_desvio", "ks", "inercia", "silhueta", "db", "ch",
              "algoritmos", "concordancia_km_ag", "pca_var", "pca_comp", "escala_ex"]:
        print(k, "=", r[k])
    for p in r["perfis"]:
        print(p)
    for nv in r["novos"]:
        print(nv)
    print("mão: etapas", len(r["mao"]["hist"]), [h["inercia"] for h in r["mao"]["hist"]])
    print("luas:", r["luas"]["db_grupos"], "grupos,", r["luas"]["db_ruido"], "ruído")
    print("hier:", r["hier"]["grupos"], r["hier"]["linkage"])
