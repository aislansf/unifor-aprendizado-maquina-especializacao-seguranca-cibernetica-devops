"""Gera as bases do notebook 09 (Agrupamento na prática).

Datasets/clientes_supermercado_segmentos_2025.csv
   2.000 clientes do supermercado, um por linha, com o comportamento de compra em 2025
   e o perfil de cada um. NÃO há coluna de resposta (nenhum rótulo de grupo): a tarefa é
   de AGRUPAMENTO, aprendizado não supervisionado. O modelo descobre os grupos sozinho.

   Comportamento (as colunas que entram no agrupamento):
   - visitas_mes: compras por mês, em média;
   - ticket_medio: R$ gastos por compra, em média;
   - dias_ultima_compra: dias desde a última compra (recência);
   - pct_promocao: % do valor comprado em itens de promoção.

   Perfil (as colunas que descrevem os grupos depois, mas não entram no agrupamento):
   idade, renda_mensal, tamanho_familia, distancia_km, localidade, canal.

   Por trás dos dados há 4 tipos de cliente, que o notebook precisa redescobrir:
   - compra do mês: vem 2 ou 3 vezes, enche o carrinho, família grande;
   - dia a dia: vem quase todo dia, cesta pequena, mora perto;
   - caçador de ofertas: compra mais da metade em promoção;
   - sumindo: não vem há mais de um mês, compra pouco.
   Os tipos se sobrepõem um pouco, como na vida real.

   A base vem com problemas de propósito, para o pipeline ter o que fazer:
   - lacunas em ticket_medio (~2%), pct_promocao (~2%) e renda_mensal (~4%);
   - erros de digitação em ticket_medio (~0,5% com 10 vezes o valor real): outliers.

Datasets/clientes_supermercado_segmentos_novos_2025.csv
   5 clientes novos: o modelo salvo diz a qual grupo cada um pertence.

Uso (na raiz do repositório):
    python tools/datasets/gerar_clientes_segmentos_2025.py
"""
import os

import numpy as np
import pandas as pd

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SAIDA = os.path.join(RAIZ, "Datasets", "clientes_supermercado_segmentos_2025.csv")
SAIDA_NOVOS = os.path.join(RAIZ, "Datasets", "clientes_supermercado_segmentos_novos_2025.csv")

rng = np.random.default_rng(909)
n = 2000

CIDADES = ["Fortaleza", "Caucaia", "Maracanaú", "Eusébio", "Aquiraz"]
PESOS_CIDADE = [0.55, 0.15, 0.14, 0.09, 0.07]
CANAIS = np.array(["Loja", "App", "Site", "WhatsApp"])

# tipo: proporção, visitas (média), ticket (mediana R$), recência (média dias), promoção (média %)
TIPOS = {
    "compra do mês":     dict(p=0.27, vis=2.6,  tic=430, rec=11, pro=18),
    "dia a dia":         dict(p=0.30, vis=13.5, tic=48,  rec=2,  pro=14),
    "caçador de ofertas": dict(p=0.25, vis=6.0,  tic=135, rec=5,  pro=58),
    "sumindo":           dict(p=0.18, vis=1.3,  tic=95,  rec=46, pro=24),
}
nomes = list(TIPOS)
tipo = rng.choice(len(nomes), n, p=[TIPOS[t]["p"] for t in nomes])
par = {k: np.array([TIPOS[t][k] for t in nomes])[tipo] for k in ["vis", "tic", "rec", "pro"]}

# ---------------------------------------------------------------- comportamento
visitas = np.clip(np.round(par["vis"] * rng.lognormal(0, 0.28, n)), 1, 25).astype(int)
ticket = np.round(par["tic"] * rng.lognormal(0, 0.30, n), 2)
recencia = np.clip(np.round(par["rec"] * rng.lognormal(0, 0.45, n)), 0, 120).astype(int)
promocao = np.round(np.clip(par["pro"] + rng.normal(0, 8, n), 0, 95), 1)

# ---------------------------------------------------------------- perfil
idade = np.clip(np.round(rng.normal(np.array([44, 40, 47, 38])[tipo], 12)), 18, 82).astype(int)
renda = np.round(np.clip(rng.lognormal(np.log(np.array([5200, 3900, 3100, 3600])[tipo]), 0.40), 1412, 25000), -1)
familia = np.clip(1 + rng.poisson(np.array([2.6, 1.0, 1.9, 1.1])[tipo]), 1, 8)
distancia = np.round(np.clip(rng.lognormal(np.log(np.array([5.5, 1.1, 4.0, 6.0])[tipo]), 0.5), 0.2, 30), 1)
localidade = rng.choice(CIDADES, n, p=PESOS_CIDADE)
p_canal = np.array([
    [0.60, 0.20, 0.12, 0.08],   # compra do mês
    [0.75, 0.15, 0.03, 0.07],   # dia a dia
    [0.35, 0.45, 0.12, 0.08],   # caçador de ofertas
    [0.45, 0.20, 0.15, 0.20],   # sumindo
])[tipo]
canal = CANAIS[(p_canal.cumsum(axis=1) > rng.random(n)[:, None]).argmax(axis=1)]

# ---------------------------------------------------------------- problemas de propósito
ticket_obs = np.where(rng.random(n) < 0.005, ticket * 10, ticket)            # vírgula esquecida
ticket_obs = np.where(rng.random(n) < 0.02, np.nan, ticket_obs)
promocao_obs = np.where(rng.random(n) < 0.02, np.nan, promocao)
renda_obs = np.where(rng.random(n) < 0.04, np.nan, renda)

df = pd.DataFrame({
    "cliente_id": np.arange(1, n + 1),
    "idade": idade,
    "renda_mensal": renda_obs,
    "tamanho_familia": familia,
    "distancia_km": distancia,
    "localidade": localidade,
    "canal": canal,
    "visitas_mes": visitas,
    "ticket_medio": ticket_obs,
    "dias_ultima_compra": recencia,
    "pct_promocao": promocao_obs,
})
df.to_csv(SAIDA, index=False, float_format="%.2f")

# ---------------------------------------------------------------- clientes novos
novos = pd.DataFrame({
    "cliente_id": [2001, 2002, 2003, 2004, 2005],
    "idade": [36, 29, 58, 44, 51],
    "renda_mensal": [6100.0, 3200.0, 2800.0, 4300.0, 3500.0],
    "tamanho_familia": [4, 1, 2, 3, 1],
    "distancia_km": [6.2, 0.8, 3.5, 4.9, 7.4],
    "localidade": ["Eusébio", "Fortaleza", "Maracanaú", "Fortaleza", "Caucaia"],
    "canal": ["Loja", "Loja", "App", "Site", "WhatsApp"],
    "visitas_mes": [3, 16, 6, 2, 1],
    "ticket_medio": [480.0, 42.0, 118.0, 390.0, 85.0],
    "dias_ultima_compra": [9, 1, 4, 13, 52],
    "pct_promocao": [15.0, 11.0, 63.0, 22.0, 30.0],
})
novos.to_csv(SAIDA_NOVOS, index=False, float_format="%.2f")

print(f"{SAIDA}: {len(df)} clientes")
print(pd.Series(np.array(nomes)[tipo]).value_counts())
print(df.describe().round(1).T)
print("lacunas:", df.isna().sum()[df.isna().sum() > 0].to_dict())
print(f"{SAIDA_NOVOS}: {len(novos)} clientes")
