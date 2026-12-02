"""Gera Datasets/clientes_supermercado_limpeza_2025.csv, a base "suja" do notebook 03 (Limpeza de dados).

Parte das 3.000 primeiras compras de Datasets/clientes_supermercado_2025.csv e acrescenta os problemas
que a aula trata:

- grafias diferentes para a mesma cidade e a mesma forma de pagamento (padronização com RapidFuzz);
- renda_mensal: coluna nova, relacionada à idade e ao valor gasto, com ausência MAR (jovens deixam em branco);
- idade, valor_gasto e satisfacao com ausência MCAR (falha de registro, ao acaso);
- nota_app: nota do aplicativo, quase toda vazia (candidata à deleção de colunas);
- 15 compras anômalas: vírgula esquecida no valor (valor × 10) e muitos itens por um valor irrisório.

Uso (na raiz do repositório):
    python tools/datasets/gerar_clientes_limpeza_2025.py
"""
import os
import numpy as np
import pandas as pd

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ORIGEM = os.path.join(RAIZ, "Datasets", "clientes_supermercado_2025.csv")
SAIDA = os.path.join(RAIZ, "Datasets", "clientes_supermercado_limpeza_2025.csv")

rng = np.random.default_rng(2025)
df = pd.read_csv(ORIGEM).head(3000).copy()
n = len(df)

# renda mensal: cresce com a idade até ~58 anos, acompanha o valor gasto, com ruído multiplicativo
idade = df["idade"].to_numpy()
base = 900 + 70 * (np.minimum(idade, 58) - 18) - 40 * np.maximum(idade - 58, 0) + 8 * df["valor_gasto"].to_numpy()
df["renda_mensal"] = np.round(base * rng.lognormal(0, 0.28, n), -1)

# nota do aplicativo (1 a 5): só quem usa o app responde, e a nota acompanha a satisfação
nota_por_satisfacao = {"Muito insatisfeito": 1, "Insatisfeito": 2, "Neutro": 3, "Satisfeito": 4, "Muito satisfeito": 5}
nota = df["satisfacao"].map(nota_por_satisfacao) + rng.integers(-1, 2, n)
df["nota_app"] = np.clip(nota, 1, 5).astype(float)
df.loc[rng.random(n) < 0.82, "nota_app"] = np.nan

# compras anômalas (antes das ausências, para não caírem em linhas vazias)
virgula = rng.choice(n, 10, replace=False)
df.loc[virgula, "valor_gasto"] = np.round(df.loc[virgula, "valor_gasto"] * 10, 2)
resto = np.setdiff1d(np.arange(n), virgula)
cadastro = rng.choice(resto, 5, replace=False)
df.loc[cadastro, "itens"] = rng.integers(40, 56, 5)
df.loc[cadastro, "valor_gasto"] = np.round(rng.uniform(8, 20, 5), 2)

# ausências MCAR: falha de registro, sem relação com nada
for coluna, taxa in [("idade", 0.03), ("valor_gasto", 0.015), ("satisfacao", 0.05)]:
    df.loc[rng.random(n) < taxa, coluna] = np.nan

# ausência MAR na renda: depende da idade (observada); jovens deixam mais em branco
p_renda = np.where(idade < 25, 0.40, np.where(idade < 35, 0.18, 0.06))
df.loc[rng.random(n) < p_renda, "renda_mensal"] = np.nan

# grafias diferentes (mesmo valor, escritas diferentes)
variantes_cidade = {
    "Fortaleza": ["fortaleza", "FORTALEZA", "Fortaleza ", "Fortaleza-CE", "Fortalesa", "Ftz"],
    "Caucaia": ["caucaia", "Caucaia ", "Caucia", "CAUCAIA"],
    "Maracanaú": ["Maracanau", "maracanaú", "Maracanú", "MARACANAU"],
    "Eusébio": ["Eusebio", "eusébio", "Euzébio"],
    "Aquiraz": ["aquiraz", "Aquiras", "AQUIRAZ "],
}
variantes_pagamento = {
    "Pix": ["PIX", "pix", " Pix"],
    "Débito": ["Debito", "débito", "Cartão de débito"],
    "Crédito": ["Credito", "crédito", "Cartão de crédito"],
    "Dinheiro": ["dinheiro", "Espécie"],
}
for coluna, variantes, taxa in [("localidade", variantes_cidade, 0.12), ("pagamento", variantes_pagamento, 0.10)]:
    sorteio = rng.random(n) < taxa
    df.loc[sorteio, coluna] = [rng.choice(variantes[v]) for v in df.loc[sorteio, coluna]]

colunas = ["cliente_id", "idade", "itens", "lojas", "valor_gasto", "renda_mensal",
           "pagamento", "localidade", "satisfacao", "fidelidade", "nota_app"]
df = df[colunas]
df["idade"] = df["idade"].astype("Int64")
df["nota_app"] = df["nota_app"].astype("Int64")
df.to_csv(SAIDA, index=False, encoding="utf-8")
print("gerado:", SAIDA, df.shape)
print(df.isna().mean().mul(100).round(1).to_string())
