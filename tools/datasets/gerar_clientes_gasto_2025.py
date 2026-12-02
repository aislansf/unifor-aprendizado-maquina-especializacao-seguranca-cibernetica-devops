"""Gera as bases do notebook 08 (Regressão na prática).

Datasets/clientes_supermercado_gasto_2025.csv
   2.000 clientes do supermercado, um por linha, com o perfil e o comportamento de 2025
   e o alvo `gasto_mensal`: quanto o cliente gasta por mês, em R$ (um número, não uma classe:
   por isso é uma tarefa de REGRESSÃO).

   A base vem com problemas de propósito, para o pipeline ter o que fazer:
   - lacunas em renda_mensal (~4%), distancia_km (~2%) e cupons_usados (~2%);
   - erros de digitação em distancia_km (~1% com 10 vezes o valor real): outliers;

   O gasto depende, de propósito, de:
   - tamanho_familia: cada pessoa a mais aumenta a compra (o sinal mais forte);
   - visitas_mes: quem vem mais gasta mais, mas cada visita a mais pesa menos (curva, não reta);
   - renda_mensal: um pouco mais de gasto com mais renda, até um teto;
   - fidelidade: +8% para quem está no programa;
   - possui_pet: ração e areia somam R$ 60 por mês;
   - distancia_km: quem mora longe compra um pouco menos aqui;
   - cupons_usados: um pouco mais de gasto (o cupom traz o cliente para a loja);
   - idade, localidade e canal: quase nada (ruído que o modelo precisa aprender a ignorar).
   Como o efeito das visitas e da família se multiplica, uma reta acerta muito, mas não tudo:
   os modelos não lineares têm espaço para ganhar.

Datasets/clientes_supermercado_gasto_novos_2025.csv
   5 clientes novos, SEM o gasto: o modelo salvo dá a previsão de cada um.

Uso (na raiz do repositório):
    python tools/datasets/gerar_clientes_gasto_2025.py
"""
import os

import numpy as np
import pandas as pd

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SAIDA = os.path.join(RAIZ, "Datasets", "clientes_supermercado_gasto_2025.csv")
SAIDA_NOVOS = os.path.join(RAIZ, "Datasets", "clientes_supermercado_gasto_novos_2025.csv")

rng = np.random.default_rng(808)
n = 2000

CIDADES = ["Fortaleza", "Caucaia", "Maracanaú", "Eusébio", "Aquiraz"]
PESOS_CIDADE = [0.55, 0.15, 0.14, 0.09, 0.07]


def gasto_esperado(familia, visitas, renda, fiel, pet, distancia, cupons):
    """Gasto mensal médio (R$) de um perfil, sem o ruído."""
    cesta = 60 + 62 * familia ** 0.8 + 0.014 * np.minimum(renda, 9000)    # R$ por "compra de referência"
    frequencia = np.minimum(visitas, 9) ** 0.65                           # cada visita a mais pesa menos; depois de 9, nada
    return (cesta * frequencia * np.where(fiel, 1.08, 1.0) * (1 - 0.01 * np.minimum(distancia, 20))
            + 60 * pet + 7 * cupons)


# ---------------------------------------------------------------- perfil
idade = np.clip(np.round(rng.normal(42, 13, n)), 18, 80).astype(int)
renda = np.round(np.clip(rng.lognormal(np.log(3800), 0.45, n), 1412, 25000), -1)
familia = np.clip(1 + rng.poisson(1.7, n), 1, 7)
localidade = rng.choice(CIDADES, n, p=PESOS_CIDADE)

jovem = np.clip((50 - idade) / 30, 0, 1)
p_canal = np.column_stack([0.45 + 0.35 * (1 - jovem), 0.10 + 0.35 * jovem, 0.05 + 0.20 * jovem, np.full(n, 0.10)])
p_canal /= p_canal.sum(axis=1, keepdims=True)
canais = np.array(["Loja", "App", "Site", "WhatsApp"])
canal = canais[(p_canal.cumsum(axis=1) > rng.random(n)[:, None]).argmax(axis=1)]

fiel = rng.random(n) < 0.42
pet = rng.random(n) < 0.35

# ---------------------------------------------------------------- comportamento
visitas = np.clip(np.round(rng.gamma(3.0, 1.4, n) + 1.2 * fiel), 1, 20).astype(int)
distancia = np.round(np.clip(rng.lognormal(np.log(4), 0.6, n), 0.3, 25), 1)
cupons = np.clip(rng.poisson(0.8 + 1.6 * fiel + 0.15 * visitas), 0, 15)

# ---------------------------------------------------------------- alvo
gasto = gasto_esperado(familia, visitas, renda, fiel, pet, distancia, cupons) * rng.lognormal(0, 0.08, n)
gasto = np.round(gasto, 2)

# ---------------------------------------------------------------- problemas de propósito
renda_obs = np.where(rng.random(n) < 0.04, np.nan, renda)
dist_obs = np.where(rng.random(n) < 0.01, distancia * 10, distancia)        # vírgula esquecida
dist_obs = np.where(rng.random(n) < 0.02, np.nan, dist_obs)
cupons_obs = np.where(rng.random(n) < 0.02, np.nan, cupons)

df = pd.DataFrame({
    "cliente_id": np.arange(1, n + 1),
    "idade": idade,
    "renda_mensal": renda_obs,
    "tamanho_familia": familia,
    "localidade": localidade,
    "canal": canal,
    "fidelidade": np.where(fiel, "Sim", "Não"),
    "possui_pet": np.where(pet, "Sim", "Não"),
    "visitas_mes": visitas,
    "distancia_km": dist_obs,
    "cupons_usados": pd.Series(cupons_obs).astype("Int64"),
    "gasto_mensal": gasto,
})
df.to_csv(SAIDA, index=False, float_format="%.2f")

# ---------------------------------------------------------------- clientes novos
novos = pd.DataFrame({
    "cliente_id": [2001, 2002, 2003, 2004, 2005],
    "idade": [34, 67, 45, 23, 51],
    "renda_mensal": [5200.0, 2900.0, 9800.0, 1800.0, 4100.0],
    "tamanho_familia": [4, 1, 3, 1, 6],
    "localidade": ["Fortaleza", "Caucaia", "Eusébio", "Fortaleza", "Maracanaú"],
    "canal": ["App", "Loja", "Site", "App", "Loja"],
    "fidelidade": ["Sim", "Não", "Sim", "Não", "Sim"],
    "possui_pet": ["Sim", "Não", "Não", "Sim", "Sim"],
    "visitas_mes": [8, 3, 5, 2, 10],
    "distancia_km": [2.5, 6.0, 8.2, 1.2, 3.4],
    "cupons_usados": [3, 0, 2, 1, 5],
})
novos.to_csv(SAIDA_NOVOS, index=False, float_format="%.2f")

print(f"{SAIDA}: {len(df)} clientes")
print(df["gasto_mensal"].describe().round(2))
print("lacunas:", df.isna().sum()[df.isna().sum() > 0].to_dict())
print(f"{SAIDA_NOVOS}: {len(novos)} clientes")
