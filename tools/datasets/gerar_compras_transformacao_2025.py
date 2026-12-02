"""Gera as bases do notebook 04 (Transformação de dados).

1. Datasets/compras_supermercado_transformacao_2025.csv
   As mesmas 3.000 primeiras compras de Datasets/clientes_supermercado_2025.csv usadas no notebook 03,
   agora LIMPAS (sem ausentes, grafias padronizadas) e com colunas novas para transformar:

   - data_hora: quando a compra aconteceu (mais compras no sábado e nos feriados);
   - renda_mensal: a mesma conta do notebook 03 (mesma semente), sem as lacunas;
   - cupons: cupons de desconto usados (quase sempre zero: coluna esparsa);
   - variacao_gasto: diferença, em reais, para a compra anterior do cliente (positiva ou negativa);
   - secao_principal: seção do supermercado onde o cliente mais gastou (24 categorias);
   - produto_destaque: código do produto mais caro da compra (centenas de códigos, muitos raros).

   O alvo é a coluna fidelidade (Sim/Não). As seções, os produtos e os cupons têm relação com ela,
   para o target encoding e os modelos terem o que aprender.

2. Datasets/feriados_2025.csv
   Feriados reais de 2025: nacionais, estaduais do Ceará e o municipal de Fortaleza. É a "fonte externa"
   do enriquecimento.

Uso (na raiz do repositório):
    python tools/datasets/gerar_compras_transformacao_2025.py
"""
import os

import numpy as np
import pandas as pd

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ORIGEM = os.path.join(RAIZ, "Datasets", "clientes_supermercado_2025.csv")
SAIDA = os.path.join(RAIZ, "Datasets", "compras_supermercado_transformacao_2025.csv")
SAIDA_FERIADOS = os.path.join(RAIZ, "Datasets", "feriados_2025.csv")

# ---------------------------------------------------------------- feriados (dados reais de 2025)
feriados = pd.DataFrame([
    ("2025-01-01", "Confraternização Universal", "Nacional"),
    ("2025-03-19", "Dia de São José", "Ceará"),
    ("2025-03-25", "Data Magna do Ceará", "Ceará"),
    ("2025-04-18", "Paixão de Cristo", "Nacional"),
    ("2025-04-21", "Tiradentes", "Nacional"),
    ("2025-05-01", "Dia do Trabalho", "Nacional"),
    ("2025-08-15", "Nossa Senhora da Assunção", "Fortaleza"),
    ("2025-09-07", "Independência do Brasil", "Nacional"),
    ("2025-10-12", "Nossa Senhora Aparecida", "Nacional"),
    ("2025-11-02", "Finados", "Nacional"),
    ("2025-11-15", "Proclamação da República", "Nacional"),
    ("2025-11-20", "Dia Nacional de Zumbi e da Consciência Negra", "Nacional"),
    ("2025-12-25", "Natal", "Nacional"),
], columns=["data", "feriado", "abrangencia"])
feriados.to_csv(SAIDA_FERIADOS, index=False, encoding="utf-8")

# ---------------------------------------------------------------- compras
rng = np.random.default_rng(2025)
df = pd.read_csv(ORIGEM).head(3000).copy()
n = len(df)

# renda mensal: mesma conta e mesma semente do notebook 03 (é o primeiro sorteio dos dois scripts)
idade = df["idade"].to_numpy()
base = 900 + 70 * (np.minimum(idade, 58) - 18) - 40 * np.maximum(idade - 58, 0) + 8 * df["valor_gasto"].to_numpy()
df["renda_mensal"] = np.round(base * rng.lognormal(0, 0.28, n), -1)

rng = np.random.default_rng(404)   # daqui em diante, sorteios próprios desta base
fiel = (df["fidelidade"] == "Sim").to_numpy()

# data da compra: sábado e feriado têm mais movimento; o feriado municipal só vale para Fortaleza
dias = pd.date_range("2025-01-01", "2025-12-31", freq="D")
peso_semana = np.array([0.85, 0.80, 0.90, 0.90, 1.10, 1.45, 1.05])       # segunda ... domingo
peso_dia = peso_semana[dias.dayofweek]
nacionais = pd.to_datetime(feriados.loc[feriados["abrangencia"].isin(["Nacional", "Ceará"]), "data"])
municipais = pd.to_datetime(feriados.loc[feriados["abrangencia"] == "Fortaleza", "data"])
datas = np.empty(n, dtype="datetime64[ns]")
for cidade in df["localidade"].unique():
    linhas = np.flatnonzero(df["localidade"].to_numpy() == cidade)
    peso = peso_dia * np.where(dias.isin(nacionais), 2.2, 1.0)
    if cidade == "Fortaleza":
        peso = peso * np.where(dias.isin(municipais), 2.2, 1.0)
    datas[linhas] = rng.choice(dias.to_numpy(), len(linhas), p=peso / peso.sum())

# hora: picos no fim da manhã e no começo da noite (loja aberta das 7h às 21h59)
horas = np.arange(7, 22)
peso_hora = np.array([0.4, 0.7, 0.9, 1.1, 1.3, 1.0, 0.8, 0.7, 0.8, 1.0, 1.3, 1.5, 1.2, 0.8, 0.4])
hora = rng.choice(horas, n, p=peso_hora / peso_hora.sum())
minuto = rng.integers(0, 60, n)
df["data_hora"] = (pd.to_datetime(datas) + pd.to_timedelta(hora, unit="h") + pd.to_timedelta(minuto, unit="m"))
df["data_hora"] = df["data_hora"].dt.strftime("%Y-%m-%d %H:%M")

# cupons: a maioria não usa nenhum; quem é do programa de fidelidade recebe e usa mais
df["cupons"] = rng.poisson(np.where(fiel, 1.1, 0.25))

# variação para a compra anterior do mesmo cliente (R$): positiva se gastou mais desta vez
anterior = df["valor_gasto"].to_numpy() * rng.lognormal(0, 0.35, n)
df["variacao_gasto"] = np.round(df["valor_gasto"].to_numpy() - anterior, 2)

# seção onde mais gastou: 24 seções com popularidades diferentes; algumas atraem mais os fiéis
secoes = {   # seção: (popularidade, afinidade com quem é fiel)
    "Mercearia": (14, 1.0), "Hortifrúti": (11, 1.5), "Açougue": (10, 1.6), "Bebidas": (9, 0.7),
    "Padaria": (8, 1.4), "Laticínios": (7, 1.1), "Limpeza": (6, 1.0), "Higiene": (5, 0.9),
    "Frios": (4.5, 1.2), "Congelados": (4, 0.9), "Cereais": (3.5, 1.1), "Massas": (3, 1.0),
    "Doces": (3, 0.8), "Peixaria": (2.5, 1.4), "Pet": (2, 1.3), "Bazar": (1.8, 0.6),
    "Rotisseria": (1.6, 1.0), "Enlatados": (1.4, 0.9), "Vinhos": (1.2, 1.2), "Orgânicos": (1.0, 1.8),
    "Bebês": (0.9, 1.5), "Importados": (0.7, 1.3), "Utilidades": (0.6, 0.6), "Papelaria": (0.4, 0.5),
}
nomes = np.array(list(secoes))
pop = np.array([p for p, _ in secoes.values()])
afin = np.array([a for _, a in secoes.values()])
p_fiel = pop * afin / (pop * afin).sum()
p_nao = pop / afin / (pop / afin).sum()
df["secao_principal"] = np.where(fiel, rng.choice(nomes, n, p=p_fiel), rng.choice(nomes, n, p=p_nao))

# produto mais caro da compra: 900 códigos, poucos muito vendidos e muitos raros (distribuição de Zipf)
k = np.arange(1, 901)
pop_prod = 1 / k ** 1.05
gosto = rng.normal(0, 1, len(k))                   # cada produto agrada mais a fiéis ou a não fiéis
q_fiel = pop_prod * np.exp(0.7 * gosto)
q_nao = pop_prod * np.exp(-0.7 * gosto)
codigos = np.array([f"P{c:04d}" for c in rng.permutation(np.arange(1, 10000))[:len(k)]])
df["produto_destaque"] = np.where(fiel, rng.choice(codigos, n, p=q_fiel / q_fiel.sum()),
                                  rng.choice(codigos, n, p=q_nao / q_nao.sum()))

df = df.rename(columns={"cliente_id": "compra_id"})
df = df.sort_values("data_hora").reset_index(drop=True)
df["compra_id"] = np.arange(1, n + 1)
colunas = ["compra_id", "data_hora", "idade", "renda_mensal", "itens", "valor_gasto", "cupons", "variacao_gasto",
           "pagamento", "localidade", "secao_principal", "produto_destaque", "satisfacao", "fidelidade"]
df = df[colunas]
df.to_csv(SAIDA, index=False, encoding="utf-8")
print("gerado:", SAIDA, df.shape)
print("gerado:", SAIDA_FERIADOS, feriados.shape)
print("produtos distintos:", df["produto_destaque"].nunique(),
      "| vistos uma vez só:", int((df["produto_destaque"].value_counts() == 1).sum()))
print("cupons = 0:", round(100 * (df["cupons"] == 0).mean(), 1), "%")
