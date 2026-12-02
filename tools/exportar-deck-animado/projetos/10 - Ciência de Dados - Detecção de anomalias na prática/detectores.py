"""Código comum ao notebook 10 e aos números do deck 10 (o mesmo do notebook, seções 4 a 8)."""
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, OutlierMixin
from sklearn.compose import ColumnTransformer
from sklearn.covariance import EllipticEnvelope
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score
from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import LocalOutlierFactor
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import OneClassSVM

RANDOM_STATE = 42
N_SPLITS = 10
SAMPLE_FRAC = 0.8
CONTAMINATION = 0.05

INTERPRETAR = "contestado"
NOMINAIS = ["canal", "forma_pagamento"]
NUMERICAS = ["itens", "valor_total", "desconto_pct", "distancia_km", "tempo_sessao_min",
             "tentativas_pagamento", "idade_conta_dias"]
CICLICAS = ["hora_sin", "hora_cos"]


def padronizar(df_raw):
    df = df_raw.copy()
    hm = df["hora_pedido"].str.split(":", expand=True).astype(int)
    hora = hm[0] + hm[1] / 60
    df["hora_sin"] = np.sin(2 * np.pi * hora / 24)
    df["hora_cos"] = np.cos(2 * np.pi * hora / 24)
    return df.drop(columns=["pedido_id", "hora_pedido"])


def make_synthetic_anomalies(X, n, random_state=None):
    rng = np.random.RandomState(random_state)
    n_contextual = n // 2
    n_extreme = n - n_contextual
    groups = [[c] for c in NOMINAIS + NUMERICAS] + [CICLICAS]
    data = {}
    for group in groups:
        idx = rng.randint(0, len(X), n_contextual)
        for c in group:
            data[c] = X[c].to_numpy()[idx]
    contextual = pd.DataFrame(data)[X.columns]

    num = X[NUMERICAS]
    iqr = num.quantile(0.75) - num.quantile(0.25)
    iqr = iqr.where(iqr > 0, num.std())
    extreme = X.iloc[rng.randint(0, len(X), n_extreme)].reset_index(drop=True)
    extreme[NUMERICAS] = extreme[NUMERICAS].astype(float)
    for i in range(n_extreme):
        for c in rng.choice(NUMERICAS, rng.randint(1, 4), replace=False):
            extreme.loc[i, c] = num[c].max() + rng.uniform(1, 3) * iqr[c]

    synthetic = pd.concat([contextual, extreme], ignore_index=True)
    kind = np.array(["contextual"] * n_contextual + ["extrema"] * n_extreme)
    return synthetic, kind


def novo_preprocessador():
    return ColumnTransformer([
        ("nominal", Pipeline([
            ("missing", SimpleImputer(strategy="most_frequent")),
            ("encoding", OneHotEncoder(sparse_output=False, drop="first", handle_unknown="ignore")),
        ]), NOMINAIS),
        ("numeric", Pipeline([
            ("missing", SimpleImputer(strategy="median")),
            ("normalization", StandardScaler()),
        ]), NUMERICAS),
        ("cyclical", Pipeline([
            ("missing", SimpleImputer(strategy="median")),
            ("normalization", StandardScaler()),
        ]), CICLICAS),
    ])


class ZScoreDetector(BaseEstimator, OutlierMixin):
    def __init__(self, robust=False, threshold=None):
        self.robust = robust
        self.threshold = threshold

    def fit(self, X, y=None):
        X = np.asarray(X, dtype=float)
        if self.robust:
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
        dist = np.maximum(dist, 0)
        if self.aggregation == "max":
            return -dist.max(axis=1)
        return -np.maximum(dist - self.k, 0).sum(axis=1)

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
        ).fit(X, X)
        self.offset_ = np.percentile(self.score_samples(X), 100 * self.contamination)
        return self

    def score_samples(self, X):
        X = np.asarray(X, dtype=float)
        return -np.mean((X - self.model_.predict(X)) ** 2, axis=1)

    def decision_function(self, X):
        return self.score_samples(X) - self.offset_

    def predict(self, X):
        return np.where(self.decision_function(X) < 0, -1, 1)


class FullDataSplit:
    def split(self, X, y=None, groups=None):
        idx = np.arange(len(X))
        yield idx, idx

    def get_n_splits(self, X=None, y=None, groups=None):
        return 1


class ResampleSplit:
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
            yield np.sort(idx), np.sort(idx)

    def get_n_splits(self, X=None, y=None, groups=None):
        return self.n_splits


def _unwrap(estimator, X):
    if isinstance(estimator, Pipeline):
        X = estimator[:-1].transform(X)
        estimator = estimator[-1]
    if isinstance(estimator, GridSearchCV):
        estimator = estimator.best_estimator_
    return estimator, np.asarray(X, dtype=float)


def get_anomaly_scores(estimator, X):
    est, X = _unwrap(estimator, X)
    if hasattr(est, "score_samples"):
        normality = est.score_samples(X)
        flagged = est.predict(X) == -1
    else:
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


scoring = make_anomaly_scorer(average_precision_score)
metrics = {
    "roc_auc": make_anomaly_scorer(roc_auc_score),
    "average_precision": make_anomaly_scorer(average_precision_score),
    "f1": make_anomaly_scorer(f1_score, use_flags=True),
    "flagged_ratio": flagged_ratio_scorer,
}


def modelos():
    return [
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
