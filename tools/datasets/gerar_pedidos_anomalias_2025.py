"""Gera as bases do notebook 10 (Detecção de anomalias na prática).

Datasets/pedidos_app_supermercado_2025.csv
   2.000 pedidos de entrega feitos pelo App, pelo Site e pelo WhatsApp do supermercado em 2025,
   um por linha. NÃO há coluna dizendo quem é anômalo: a tarefa é de DETECÇÃO DE ANOMALIAS,
   aprendizado não supervisionado. O modelo aponta os pedidos que fogem do padrão.

   Colunas que entram na detecção:
   - canal: App, Site ou WhatsApp;
   - forma_pagamento: Pix, Crédito, Débito ou Dinheiro (na entrega);
   - hora_pedido: horário em que o pedido foi fechado (HH:MM);
   - itens: quantidade de itens no carrinho;
   - valor_total: R$ do pedido, já com o desconto;
   - desconto_pct: % de desconto dos cupons;
   - distancia_km: km da loja até o endereço de entrega;
   - tempo_sessao_min: minutos entre abrir o App e fechar o pedido;
   - tentativas_pagamento: quantas vezes o pagamento foi tentado;
   - idade_conta_dias: dias desde o cadastro do cliente.

   Coluna que NÃO entra na detecção (serve só para interpretar o resultado, como a
   sleep_efficiency do notebook de referência):
   - contestado: "Sim" se, semanas depois, o titular do cartão disse que não fez a compra.

   Por trás dos dados há três tipos de pedido normal (reposição, compra do mês e caça às
   ofertas) e ~1,5% de pedidos fraudulentos: conta recém-criada, madrugada, poucos itens
   caros, várias tentativas de pagamento, endereço longe e sessão rápida. Cada fraude tem só
   uma parte desses traços, então várias são anomalias de COMBINAÇÃO, não de valor extremo.

   Problemas de propósito:
   - lacunas em tempo_sessao_min (~2%) e distancia_km (~1%);
   - 6 valores totais digitados sem a vírgula (10 vezes o valor real): anomalias de erro.

Datasets/pedidos_app_supermercado_novos_2025.csv
   5 pedidos novos: o modelo salvo diz se cada um é anômalo.

Uso (na raiz do repositório):
    python tools/datasets/gerar_pedidos_anomalias_2025.py
"""
import os

import numpy as np
import pandas as pd

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SAIDA = os.path.join(RAIZ, "Datasets", "pedidos_app_supermercado_2025.csv")
SAIDA_NOVOS = os.path.join(RAIZ, "Datasets", "pedidos_app_supermercado_novos_2025.csv")

rng = np.random.default_rng(1010)
n = 2000
n_fraude = 30
n_normal = n - n_fraude


def hora_txt(h):
    h = np.mod(h, 24)
    hh = np.floor(h).astype(int)
    mm = np.floor((h - hh) * 60).astype(int)
    return np.array([f"{a:02d}:{b:02d}" for a, b in zip(hh, mm)])


# ---------------------------------------------------------------- pedidos normais
# tipo: proporção, itens (mediana), R$ por item (mediana), desconto (média %), sessão (min)
TIPOS = {
    "reposição":     dict(p=0.45, itens=8,  preco=11.5, desc=2.0,  sessao=6.0),
    "compra do mês": dict(p=0.30, itens=50, preco=9.5,  desc=3.0,  sessao=22.0),
    "ofertas":       dict(p=0.25, itens=20, preco=10.0, desc=24.0, sessao=13.0),
}
nomes = list(TIPOS)
tipo = rng.choice(len(nomes), n_normal, p=[TIPOS[t]["p"] for t in nomes])
par = {k: np.array([TIPOS[t][k] for t in nomes])[tipo] for k in ["itens", "preco", "desc", "sessao"]}

itens = np.clip(np.round(par["itens"] * rng.lognormal(0, 0.30, n_normal)), 1, 120).astype(int)
preco = par["preco"] * rng.lognormal(0, 0.22, n_normal)
desconto = np.where(tipo == 2, np.clip(rng.normal(par["desc"], 6, n_normal), 5, 45),
                    np.where(rng.random(n_normal) < 0.35, np.clip(rng.normal(6, 3, n_normal), 1, 15), 0))
desconto = np.round(desconto, 1)
valor = np.round(itens * preco * (1 - desconto / 100), 2)
# sessão cresce com o carrinho
sessao = np.round(np.clip(par["sessao"] * rng.lognormal(0, 0.35, n_normal) * (itens / par["itens"]) ** 0.4, 1.5, 90), 1)
distancia = np.round(np.clip(rng.lognormal(np.log(3.2), 0.55, n_normal), 0.3, 18), 1)
# horário: picos de manhã cedo (reposição), almoço e noite
pico = rng.choice(3, n_normal, p=[0.30, 0.25, 0.45])
hora = np.clip(np.array([8.0, 12.5, 19.5])[pico] + rng.normal(0, 1.0, n_normal) * np.array([1.3, 1.5, 1.6])[pico], 6.0, 23.4)
tentativas = rng.choice([1, 2, 3], n_normal, p=[0.90, 0.08, 0.02])
idade_conta = np.clip(np.round(rng.lognormal(np.log(420), 0.9, n_normal)), 1, 2600).astype(int)
canal = rng.choice(["App", "Site", "WhatsApp"], n_normal, p=[0.60, 0.25, 0.15])
pagamento = rng.choice(["Pix", "Crédito", "Débito", "Dinheiro"], n_normal, p=[0.40, 0.40, 0.12, 0.08])
contestado = rng.random(n_normal) < 0.004

normal = pd.DataFrame({
    "canal": canal, "forma_pagamento": pagamento, "hora": hora, "itens": itens, "valor_total": valor,
    "desconto_pct": desconto, "distancia_km": distancia, "tempo_sessao_min": sessao,
    "tentativas_pagamento": tentativas, "idade_conta_dias": idade_conta, "contestado": contestado,
})

# ---------------------------------------------------------------- fraudes (cada uma com parte dos traços)
f = n_fraude
traco = rng.random((f, 5)) < np.array([0.75, 0.55, 0.55, 0.45, 0.65])   # conta nova, madrugada, tentativas, longe, sessão curta
traco[traco.sum(axis=1) < 2, 0] = True
itens_f = rng.integers(1, 13, f)
preco_f = rng.uniform(35, 160, f)                     # bebidas importadas, eletroportáteis
valor_f = np.round(itens_f * preco_f, 2)
fraude = pd.DataFrame({
    "canal": rng.choice(["App", "Site", "WhatsApp"], f, p=[0.55, 0.40, 0.05]),
    "forma_pagamento": rng.choice(["Crédito", "Pix"], f, p=[0.92, 0.08]),
    "hora": np.where(traco[:, 1], rng.uniform(1.0, 5.0, f), rng.uniform(9, 22, f)),
    "itens": itens_f,
    "valor_total": valor_f,
    "desconto_pct": np.where(rng.random(f) < 0.3, np.round(rng.uniform(1, 10, f), 1), 0.0),
    "distancia_km": np.round(np.where(traco[:, 3], rng.uniform(16, 38, f), rng.lognormal(np.log(3.2), 0.5, f)), 1),
    "tempo_sessao_min": np.round(np.where(traco[:, 4], rng.uniform(0.4, 1.6, f), rng.uniform(3, 9, f)), 1),
    "tentativas_pagamento": np.where(traco[:, 2], rng.integers(3, 7, f), rng.choice([1, 2], f)),
    "idade_conta_dias": np.where(traco[:, 0], rng.integers(0, 4, f), rng.integers(20, 400, f)),
    "contestado": rng.random(f) < 0.6,
})

df = pd.concat([normal, fraude], ignore_index=True)
df = df.sample(frac=1, random_state=10).reset_index(drop=True)

# ---------------------------------------------------------------- problemas de propósito
erro = rng.choice(np.where(df["valor_total"] > 80)[0], 6, replace=False)
df.loc[erro, "valor_total"] = df.loc[erro, "valor_total"] * 10                # vírgula esquecida
df.loc[rng.random(n) < 0.02, "tempo_sessao_min"] = np.nan
df.loc[rng.random(n) < 0.01, "distancia_km"] = np.nan

df.insert(0, "pedido_id", np.arange(100001, 100001 + n))
df.insert(3, "hora_pedido", hora_txt(df.pop("hora").to_numpy()))
df["contestado"] = np.where(df["contestado"], "Sim", "Não")
df.to_csv(SAIDA, index=False, float_format="%.2f")

# ---------------------------------------------------------------- pedidos novos
novos = pd.DataFrame({
    "pedido_id": [102001, 102002, 102003, 102004, 102005],
    "canal": ["App", "Site", "App", "WhatsApp", "Site"],
    "forma_pagamento": ["Pix", "Crédito", "Crédito", "Dinheiro", "Crédito"],
    "hora_pedido": ["08:12", "19:40", "03:17", "12:05", "02:48"],
    "itens": [9, 52, 4, 18, 3],
    "valor_total": [104.30, 486.90, 612.40, 151.20, 389.70],
    "desconto_pct": [0.0, 4.0, 0.0, 22.0, 0.0],
    "distancia_km": [2.1, 4.8, 29.5, 3.0, 6.2],
    "tempo_sessao_min": [5.5, 24.0, 0.8, 12.5, 1.1],
    "tentativas_pagamento": [1, 1, 5, 1, 4],
    "idade_conta_dias": [610, 1240, 0, 380, 1],
})
novos.to_csv(SAIDA_NOVOS, index=False, float_format="%.2f")

print(f"{SAIDA}: {len(df)} pedidos ({n_fraude} fraudes escondidas, 6 erros de digitação)")
print(df.describe().round(1).T)
print("lacunas:", df.isna().sum()[df.isna().sum() > 0].to_dict())
print("contestados:", (df["contestado"] == "Sim").sum())
print(f"{SAIDA_NOVOS}: {len(novos)} pedidos")
