"""Números do deck 10 (Detecção de anomalias na prática), calculados com a base da aula.

Tudo o que aparece nos slides sai daqui (as mesmas contas do notebook 10):
    python analise.py            -> recalcula tudo e grava analise.json
O gerador de slides (gerar_slides.py) lê analise.json (ou chama `calcular()` se ele não existir).
"""
import json
import os
import sys
import warnings

os.environ["PYTHONWARNINGS"] = "ignore"
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.covariance import EllipticEnvelope
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score
from sklearn.model_selection import GridSearchCV, cross_validate
from sklearn.neighbors import LocalOutlierFactor
from sklearn.pipeline import Pipeline
from sklearn.svm import OneClassSVM

from detectores import (CICLICAS, CONTAMINATION, INTERPRETAR, N_SPLITS, NOMINAIS, NUMERICAS, RANDOM_STATE,
                        SAMPLE_FRAC, AutoencoderDetector, FullDataSplit, ResampleSplit, get_anomaly_scores,
                        make_synthetic_anomalies, metrics, modelos, novo_preprocessador, padronizar, scoring)

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
BASE = os.path.join(RAIZ, "Datasets", "pedidos_app_supermercado_2025.csv")
NOVOS = os.path.join(RAIZ, "Datasets", "pedidos_app_supermercado_novos_2025.csv")
JSON = os.path.join(AQUI, "analise.json")


def f(v, c=4):
    return round(float(v), c)


def contorno(xx, yy, zz, nivel=0.0):
    """Curvas de nível de zz (grade) como listas de pontos, pelo matplotlib."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cs = plt.contour(xx, yy, zz, levels=[nivel])
    out = [p.round(3).tolist() for p in cs.get_paths()[0].to_polygons(closed_only=False)]
    plt.close("all")
    return out


def isolar(P, alvo, rng, max_cortes=40):
    """Cortes aleatórios (como numa árvore do Isolation Forest) até o ponto `alvo` ficar sozinho."""
    idx = np.arange(len(P))
    caixa = [P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()]
    cortes = []
    while len(idx) > 1 and len(cortes) < max_cortes:
        j = rng.integers(0, 2)
        lo, hi = P[idx, j].min(), P[idx, j].max()
        if hi - lo < 1e-9:
            continue
        v = rng.uniform(lo, hi)
        lado = P[alvo, j] < v
        cortes.append({"eixo": int(j), "valor": float(v), "caixa": [float(c) for c in caixa], "restam": None})
        idx = idx[(P[idx, j] < v) == lado]
        if j == 0:
            caixa = [caixa[0], v, caixa[2], caixa[3]] if lado else [v, caixa[1], caixa[2], caixa[3]]
        else:
            caixa = [caixa[0], caixa[1], caixa[2], v] if lado else [caixa[0], caixa[1], v, caixa[3]]
        cortes[-1]["restam"] = int(len(idx))
        cortes[-1]["caixa_depois"] = [float(c) for c in caixa]
    return cortes


def calcular():
    r = {}
    df_raw = pd.read_csv(BASE)
    df = padronizar(df_raw)
    X = df.drop(columns=[INTERPRETAR])
    r["n"] = len(df_raw)
    r["colunas"] = df_raw.shape[1]
    r["lacunas"] = {k: int(v) for k, v in df_raw.isna().sum().items() if v > 0}
    r["contestados"] = int(df_raw[INTERPRETAR].eq("Sim").sum())
    r["valor_top"] = df_raw["valor_total"].sort_values(ascending=False).head(8).round(2).tolist()
    r["descr"] = df_raw[NUMERICAS].describe().round(2).to_dict()
    hm = df_raw["hora_pedido"].str.split(":", expand=True).astype(int)
    hora = (hm[0] + hm[1] / 60).to_numpy()
    r["madrugada"] = int((hora < 6).sum())

    # ---------------------------------------------------------------- IQR por coluna
    out_iqr = {}
    cercas = {}
    for c in NUMERICAS:
        s = df_raw[c].dropna()
        q1, q3 = s.quantile([0.25, 0.75])
        i = q3 - q1
        lo, hi = q1 - 1.5 * i, q3 + 1.5 * i
        out_iqr[c] = int(((s < lo) | (s > hi)).sum())
        cercas[c] = [f(q1, 2), f(q3, 2), f(i, 2), f(lo, 2), f(hi, 2), f(s.min(), 2), f(s.median(), 2), f(s.max(), 2)]
    r["iqr_outliers"] = out_iqr
    r["iqr_cercas"] = cercas

    # ---------------------------------------------------------------- hora cíclica
    def ang(h):
        return np.array([np.sin(2 * np.pi * h / 24), np.cos(2 * np.pi * h / 24)])
    r["hora_ex"] = {"23_01_bruto": 22.0, "23_01_ciclico": f(np.linalg.norm(ang(23) - ang(1)), 3),
                    "13_15_ciclico": f(np.linalg.norm(ang(13) - ang(15)), 3), "12_00_ciclico": f(np.linalg.norm(ang(12) - ang(0)), 3)}
    r["hora_hist"] = np.histogram(hora, bins=24, range=(0, 24))[0].tolist()

    # ---------------------------------------------------------------- Z-Score clássico x robusto (valor_total)
    v = df_raw["valor_total"].to_numpy()
    mu, sd = v.mean(), v.std()
    med = np.median(v)
    mad = 1.4826 * np.median(np.abs(v - med))
    sem_erro = np.sort(v)[:-6]
    r["z"] = {"media": f(mu, 2), "desvio": f(sd, 2), "media_sem_erros": f(sem_erro.mean(), 2), "desvio_sem_erros": f(sem_erro.std(), 2),
              "mediana": f(med, 2), "mad": f(mad, 2), "limite_classico": f(mu + 3 * sd, 2), "limite_robusto": f(med + 3.5 * mad, 2),
              "marca_classico": int((np.abs(v - mu) / sd > 3).sum()), "marca_robusto": int((np.abs(v - med) / mad > 3.5).sum())}
    # um pedido suspeito: poucos itens e valor alto, que o z clássico deixa passar
    ratio = df_raw["valor_total"] / df_raw["itens"]
    cand = df_raw[(ratio > 45) & (df_raw["valor_total"] < 1500)].copy()
    cand["z_c"] = (cand["valor_total"] - mu) / sd
    cand["z_r"] = (cand["valor_total"] - med) / mad
    ex = cand[(cand["z_c"] < 3)].sort_values("valor_total", ascending=False).iloc[0]
    r["z"]["exemplo"] = {"pedido_id": int(ex["pedido_id"]), "valor": f(ex["valor_total"], 2), "itens": int(ex["itens"]),
                         "z_classico": f(ex["z_c"], 2), "z_robusto": f(ex["z_r"], 2)}

    # ---------------------------------------------------------------- uma coluna por vez não basta (itens x valor)
    m2 = df_raw[df_raw["valor_total"] < 1500][["itens", "valor_total"]].to_numpy(float)
    ee2 = EllipticEnvelope(contamination=CONTAMINATION, random_state=RANDOM_STATE).fit(m2)
    pid2 = df_raw[df_raw["valor_total"] < 1500]["pedido_id"].to_numpy()
    # o pedido do exemplo: dentro das cercas do IQR nas duas colunas, mas longe da elipse
    lo_i, hi_i = cercas["itens"][3], cercas["itens"][4]
    lo_v, hi_v = cercas["valor_total"][3], cercas["valor_total"][4]
    d2 = ee2.mahalanobis(m2)
    dentro = (m2[:, 0] >= lo_i) & (m2[:, 0] <= hi_i) & (m2[:, 1] >= lo_v) & (m2[:, 1] <= hi_v)
    k = int(np.argmax(np.where(dentro & (m2[:, 1] / m2[:, 0] > 45), d2, -1)))
    evals, evecs = np.linalg.eigh(ee2.covariance_)
    r["juntas"] = {"pedido_id": int(pid2[k]), "itens": int(m2[k, 0]), "valor": f(m2[k, 1], 2), "mahal2": f(d2[k], 2),
                   "limite2": f(-ee2.offset_, 2), "centro": ee2.location_.round(3).tolist(),
                   "eixos": evecs.round(5).tolist(), "autovalores": evals.round(4).tolist(),
                   "cercas_itens": [lo_i, hi_i], "cercas_valor": [lo_v, hi_v],
                   "marca_2d": int((ee2.predict(m2) == -1).sum()), "n_2d": len(m2)}
    rng = np.random.default_rng(7)
    am = rng.choice(len(m2), 340, replace=False)
    am = np.union1d(am, [k])
    r["juntas"]["pontos"] = [[int(m2[i, 0]), f(m2[i, 1], 1), int(ee2.predict(m2[i:i + 1])[0] == -1), int(i == k)] for i in am]

    # ---------------------------------------------------------------- Isolation Forest à mão (2D, padronizado)
    rng = np.random.default_rng(3)
    base = m2[(m2[:, 1] / m2[:, 0] < 25)]
    amostra = base[rng.choice(len(base), 59, replace=False)]
    P = np.vstack([amostra, m2[k]])
    mu2, sd2 = P.mean(axis=0), P.std(axis=0)
    Ps = (P - mu2) / sd2
    an = len(P) - 1
    cen = np.argmin(((Ps - np.median(Ps, axis=0)) ** 2).sum(axis=1))
    melhor = None
    for semente in range(200):
        ca = isolar(Ps, an, np.random.default_rng(semente))
        cn = isolar(Ps, cen, np.random.default_rng(semente + 1000))
        if 2 <= len(ca) <= 3 and 8 <= len(cn) <= 9:
            melhor = (semente, ca, cn)
            break
    sem, ca, cn = melhor
    medias_a, medias_n, ns = [], [], [1, 2, 5, 10, 25, 50, 100, 200]
    la = [len(isolar(Ps, an, np.random.default_rng(10_000 + t))) for t in range(200)]
    ln = [len(isolar(Ps, cen, np.random.default_rng(20_000 + t))) for t in range(200)]
    for t in ns:
        medias_a.append(f(np.mean(la[:t]), 2))
        medias_n.append(f(np.mean(ln[:t]), 2))
    r["iforest"] = {"pontos": Ps.round(3).tolist(), "anomalo": int(an), "normal": int(cen), "semente": sem,
                    "cortes_anomalo": ca, "cortes_normal": cn, "arvores": ns, "media_anomalo": medias_a, "media_normal": medias_n,
                    "real": P.round(1).tolist()}

    # ---------------------------------------------------------------- LOF (exemplo inventado)
    rng = np.random.default_rng(27)
    denso = rng.normal([2.0, 2.0], 0.18, (22, 2))
    esparso = rng.uniform([4.6, 1.6], [7.4, 4.4], (24, 2))
    A = np.array([[2.0, 3.0]])               # perto do grupo denso, mas fora dele
    L = np.vstack([denso, esparso, A])
    lof = LocalOutlierFactor(n_neighbors=5).fit(L)
    sc = -lof.negative_outlier_factor_
    from sklearn.neighbors import NearestNeighbors
    nn = NearestNeighbors(n_neighbors=6).fit(L)
    dist, ind = nn.kneighbors(L)
    # um ponto do grupo espalhado: mais longe dos vizinhos que A, mas com LOF perto de 1
    md = dist[:, 1:].mean(axis=1)
    cand_b = [j for j in range(22, 46) if md[j] > 1.3 * md[-1]]
    b = min(cand_b, key=lambda j: abs(sc[j] - 1))
    r["lof"] = {"pontos": L.round(3).tolist(), "lof": sc.round(2).tolist(), "a": len(L) - 1, "b": b,
                "viz_a": ind[-1, 1:].tolist(), "viz_b": ind[b, 1:].tolist(),
                "dist_a": f(dist[-1, 1:].mean(), 2), "dist_b": f(dist[b, 1:].mean(), 2),
                "dist_viz_a": f(np.mean([dist[j, 1:].mean() for j in ind[-1, 1:]]), 2),
                "dist_viz_b": f(np.mean([dist[j, 1:].mean() for j in ind[b, 1:]]), 2)}

    # ---------------------------------------------------------------- One-Class SVM (itens x valor, padronizado)
    sub = m2[rng.choice(len(m2), 400, replace=False)]
    mu3, sd3 = sub.mean(axis=0), sub.std(axis=0)
    S = (sub - mu3) / sd3
    xx, yy = np.meshgrid(np.linspace(-2.2, 4.2, 140), np.linspace(-2.2, 4.8, 150))
    oc = {}
    for nu in [0.02, 0.05, 0.2]:
        m = OneClassSVM(kernel="rbf", nu=nu, gamma="scale").fit(S)
        zz = m.decision_function(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)
        oc[str(nu)] = {"curvas": contorno(xx, yy, zz), "fora": int((m.predict(S) == -1).sum()), "vetores": int(len(m.support_))}
    r["ocsvm"] = {"pontos": (S.round(3)).tolist(), "nu": oc, "media": mu3.round(2).tolist(), "desvio": sd3.round(2).tolist()}

    # ---------------------------------------------------------------- conjunto aumentado
    n_an = int(round(CONTAMINATION / (1 - CONTAMINATION) * len(X)))
    X_synth, kind = make_synthetic_anomalies(X, n_an, random_state=RANDOM_STATE)
    X_aug = pd.concat([X, X_synth], ignore_index=True)
    y_aug = np.r_[np.zeros(len(X), dtype=int), np.ones(len(X_synth), dtype=int)]
    anomaly_kind = np.r_[["real"] * len(X), kind]
    r["sinteticas"] = {"n": n_an, "contextual": int((kind == "contextual").sum()), "extrema": int((kind == "extrema").sum())}
    ctx = X_synth[kind == "contextual"].iloc[0]
    r["sinteticas"]["ex_contextual"] = {c: (ctx[c] if isinstance(ctx[c], str) else f(ctx[c], 2)) for c in NOMINAIS + NUMERICAS}
    ext_i = np.where(kind == "extrema")[0][0]
    base_ext = X_synth.iloc[ext_i]
    r["sinteticas"]["ex_extrema"] = {c: (base_ext[c] if isinstance(base_ext[c], str) else f(base_ext[c], 2)) for c in NOMINAIS + NUMERICAS}
    r["sinteticas"]["max_real"] = {c: f(X[c].max(), 2) for c in NUMERICAS}

    # ---------------------------------------------------------------- comparação dos 7
    linhas, melhores = [], {}
    for nome, modelo, grade in modelos():
        gs = GridSearchCV(modelo, grade, scoring=scoring, n_jobs=-1, cv=FullDataSplit(), error_score=0.0)
        ap = Pipeline([("preprocessor", novo_preprocessador()), ("model", gs)])
        s = pd.DataFrame(cross_validate(ap, X_aug, y_aug, cv=ResampleSplit(N_SPLITS, SAMPLE_FRAC, RANDOM_STATE), n_jobs=-1, scoring=metrics))
        s["model_name"] = nome
        linhas.append(s)
        ap.fit(X_aug, y_aug)
        melhores[nome] = ap[-1].best_params_
        print(f"{nome:28s} ok", flush=True)
    res = pd.concat(linhas, ignore_index=True)
    q = ["test_roc_auc", "test_average_precision", "test_f1", "test_flagged_ratio", "fit_time"]
    mean, std = res.groupby("model_name", sort=False)[q].mean(), res.groupby("model_name", sort=False)[q].std()
    quality = ["test_roc_auc", "test_average_precision", "test_f1"]
    wins = (mean[quality] == mean[quality].max()).sum(axis=1)
    ranking = mean.assign(vitorias=wins).sort_values(["vitorias", "test_average_precision"], ascending=False)
    winner = ranking.index[0]
    r["resultados"] = [{"modelo": m, "roc_auc": f(mean.loc[m, "test_roc_auc"]), "ap": f(mean.loc[m, "test_average_precision"]),
                        "f1": f(mean.loc[m, "test_f1"]), "marcados": f(mean.loc[m, "test_flagged_ratio"]),
                        "roc_auc_sd": f(std.loc[m, "test_roc_auc"]), "ap_sd": f(std.loc[m, "test_average_precision"]),
                        "f1_sd": f(std.loc[m, "test_f1"]), "segundos": f(mean.loc[m, "fit_time"], 2),
                        "vitorias": int(wins[m]), "params": {k: (list(v) if isinstance(v, tuple) else v) for k, v in melhores[m].items()}}
                       for m in ranking.index]
    r["vencedor"] = winner

    # ---------------------------------------------------------------- todos nos pedidos reais (top 100 por score)
    contest = df_raw[INTERPRETAR].eq("Sim").to_numpy()
    reais = []
    ajustados = {}
    for nome, modelo, grade in modelos():
        a = Pipeline([("preprocessor", novo_preprocessador()), ("model", clone(modelo).set_params(**melhores[nome]))]).fit(X)
        ajustados[nome] = a
        s, fl = get_anomaly_scores(a, X)
        top = np.argsort(-s)[:100]
        reais.append({"modelo": nome, "marcados": int(fl.sum()), "contestados_top100": int(contest[top].sum()),
                      "contestados_marcados": int(contest[fl].sum())})
    r["reais"] = reais

    # ---------------------------------------------------------------- vencedor: escolha no aumentado, reajuste no real
    nome, modelo, grade = [m for m in modelos() if m[0] == winner][0]
    tuning = Pipeline([("preprocessor", novo_preprocessador()),
                       ("model", GridSearchCV(modelo, grade, scoring=scoring, n_jobs=-1, cv=FullDataSplit(), error_score=0.0))]).fit(X_aug, y_aug)
    s_aug, fl_aug = get_anomaly_scores(tuning, X_aug)
    r["aumentado"] = {"roc_auc": f(roc_auc_score(y_aug, s_aug)), "ap": f(average_precision_score(y_aug, s_aug)), "f1": f(f1_score(y_aug, fl_aug)),
                      "por_tipo": {t: f(fl_aug[anomaly_kind == t].mean(), 4) for t in ["real", "contextual", "extrema"]},
                      "params": {k: v for k, v in tuning[-1].best_params_.items()}}
    final = ajustados[winner]
    score, flag = get_anomaly_scores(final, X)
    r["final"] = {"marcados": int(flag.sum()), "contestados_marcados": int(contest[flag].sum()),
                  "taxa_anomalia": f(contest[flag].mean()), "taxa_normal": f(contest[~flag].mean()),
                  "limiar": f(np.min(score[flag]), 3), "score_max": f(score.max(), 2)}
    da = df_raw.assign(score=score, anomalia=np.where(flag, "Anomalia", "Normal"), madrugada=hora < 6)
    perf = da.groupby("anomalia").agg(
        n=("pedido_id", "size"),
        contestado=(INTERPRETAR, lambda s: s.eq("Sim").mean()),
        madrugada=("madrugada", "mean"),
        credito=("forma_pagamento", lambda s: s.eq("Crédito").mean()),
        **{c: (c, "median") for c in NUMERICAS},
    )
    r["perfil"] = {g: {k: f(v, 3) for k, v in row.items()} for g, row in perf.iterrows()}
    Xt = final[0].transform(X)
    nomes_t = [n.split("__")[1] for n in final[0].get_feature_names_out()]
    zabs = pd.DataFrame(np.abs(Xt), columns=nomes_t).drop(columns=[n for n in nomes_t if n.startswith(("canal_", "forma_"))])
    top = np.argsort(-score)[:10]
    r["top"] = [{"pedido_id": int(df_raw.iloc[i]["pedido_id"]), "score": f(score[i], 1), "hora": df_raw.iloc[i]["hora_pedido"],
                 "itens": int(df_raw.iloc[i]["itens"]), "valor": f(df_raw.iloc[i]["valor_total"], 2),
                 "sessao": None if pd.isna(df_raw.iloc[i]["tempo_sessao_min"]) else f(df_raw.iloc[i]["tempo_sessao_min"], 1),
                 "distancia": None if pd.isna(df_raw.iloc[i]["distancia_km"]) else f(df_raw.iloc[i]["distancia_km"], 1),
                 "tentativas": int(df_raw.iloc[i]["tentativas_pagamento"]), "conta": int(df_raw.iloc[i]["idade_conta_dias"]),
                 "contestado": df_raw.iloc[i][INTERPRETAR], "variavel": zabs.iloc[i].idxmax()} for i in top]
    r["hist_score"] = np.histogram(score, bins=30)[0].tolist()
    r["hist_bordas"] = [f(score.min(), 3), f(score.max(), 3)]

    # mapa 2D (PCA)
    pca = PCA(n_components=2, random_state=RANDOM_STATE).fit(Xt)
    Z = pca.transform(Xt)
    rng = np.random.default_rng(1)
    am = np.union1d(rng.choice(len(X), 500, replace=False), np.where(flag)[0])
    r["pca_var"] = pca.explained_variance_ratio_.round(3).tolist()
    r["pca_pontos"] = [[f(Z[i, 0], 3), f(Z[i, 1], 3), int(flag[i]), int(contest[i])] for i in am]

    # Autoencoder: erro de reconstrução de um pedido normal e de um suspeito
    ae_p = melhores["Autoencoder"]
    ae = AutoencoderDetector(contamination=CONTAMINATION, random_state=RANDOM_STATE, **ae_p)
    pre = novo_preprocessador().fit(X)
    Xp = pre.transform(X)
    ae.fit(Xp)
    rec = ae.model_.predict(Xp)
    err = ((Xp - rec) ** 2).mean(axis=1)
    cols = [n.split("__")[1] for n in pre.get_feature_names_out()]
    sel = [cols.index(c) for c in NUMERICAS + CICLICAS]
    i_norm = int(np.argsort(err)[len(err) // 2])
    i_sus = int(np.argmax(np.where(contest, err, -1)))
    r["autoencoder"] = {"params": {k: (list(v) if isinstance(v, tuple) else v) for k, v in ae_p.items()},
                        "colunas": NUMERICAS + CICLICAS, "limiar": f(-ae.offset_, 4),
                        "normal": {"pedido_id": int(df_raw.iloc[i_norm]["pedido_id"]), "entrada": Xp[i_norm, sel].round(2).tolist(),
                                   "saida": rec[i_norm, sel].round(2).tolist(), "erro": f(err[i_norm], 4)},
                        "suspeito": {"pedido_id": int(df_raw.iloc[i_sus]["pedido_id"]), "entrada": Xp[i_sus, sel].round(2).tolist(),
                                     "saida": rec[i_sus, sel].round(2).tolist(), "erro": f(err[i_sus], 4)},
                        "mediana_erro": f(np.median(err), 4)}

    # pedidos novos
    nv = pd.read_csv(NOVOS)
    Xn = padronizar(nv)
    sn, fn = get_anomaly_scores(final, Xn)
    zn = pd.DataFrame(np.abs(final[0].transform(Xn)), columns=nomes_t).drop(columns=[n for n in nomes_t if n.startswith(("canal_", "forma_"))])
    r["novos"] = [{**{k: (v.item() if hasattr(v, "item") else v) for k, v in nv.iloc[i].items()},
                   "score": f(sn[i], 1), "anomalia": bool(fn[i]), "variavel": zn.iloc[i].idxmax()} for i in range(len(nv))]
    return r


def carregar():
    if os.path.exists(JSON):
        return json.load(open(JSON, encoding="utf-8"))
    r = calcular()
    json.dump(r, open(JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    return r


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    r = calcular()
    json.dump(r, open(JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    for k in ["n", "lacunas", "contestados", "valor_top", "madrugada", "iqr_outliers", "hora_ex", "z", "sinteticas", "vencedor",
              "aumentado", "final", "perfil", "pca_var", "reais"]:
        print(k, "=", r[k])
    for k in ["juntas"]:
        print(k, {a: b for a, b in r[k].items() if a != "pontos"})
    print("iforest:", len(r["iforest"]["cortes_anomalo"]), len(r["iforest"]["cortes_normal"]), r["iforest"]["media_anomalo"], r["iforest"]["media_normal"])
    print("lof:", {a: b for a, b in r["lof"].items() if a != "pontos" and a != "lof"}, r["lof"]["lof"][r["lof"]["a"]], r["lof"]["lof"][r["lof"]["b"]])
    print("ocsvm:", {k: (v["fora"], v["vetores"], len(v["curvas"])) for k, v in r["ocsvm"]["nu"].items()})
    for x in r["resultados"]:
        print(x)
    for x in r["top"]:
        print(x)
    print("ae:", r["autoencoder"]["normal"]["erro"], r["autoencoder"]["suspeito"]["erro"], r["autoencoder"]["limiar"], r["autoencoder"]["mediana_erro"])
    for x in r["novos"]:
        print(x)
