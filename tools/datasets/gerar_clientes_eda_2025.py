"""Gera a base do notebook 05 (Análise exploratória de dados).

Datasets/clientes_supermercado_eda_2025.csv
   As mesmas 3.000 compras de Datasets/compras_supermercado_transformacao_2025.csv (notebook 04),
   com colunas novas e com os "achados" que cada fase da análise exploratória deve encontrar:

   - canal: onde a compra foi feita (Loja, App, Site, WhatsApp); os mais novos usam mais o app e o
     site, os mais velhos a loja física, e Aquiraz e Eusébio pedem mais pelo WhatsApp;
   - frequencia_visita: com que frequência o cliente compra (Mensal < Quinzenal < Semanal < Diária),
     ligada à fidelidade;
   - usa_app e nota_app: só quem usa o app dá nota (1 a 5); para os outros, a nota fica vazia
     (ausência ESTRUTURAL); as notas se concentram no 4;
   - tempo_loja_min: minutos dentro da loja, só para o canal Loja (outra ausência estrutural);
   - pontos_programa: pontos do programa de fidelidade, 1 ponto por real gasto (redundante com
     valor_gasto, de propósito);
   - renda_mensal com 9% de lacunas (o cliente não informou: ausência DESCONHECIDA);
   - localidade e pagamento com poucas lacunas (ausência residual, menos de 1%);
   - duas compras duplicadas (mesmo conteúdo, compra_id diferente);
   - três rendas muito acima das outras (discrepantes de verdade).

Uso (na raiz do repositório):
    python tools/datasets/gerar_clientes_eda_2025.py
"""
import os

import numpy as np
import pandas as pd

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ORIGEM = os.path.join(RAIZ, "Datasets", "compras_supermercado_transformacao_2025.csv")
SAIDA = os.path.join(RAIZ, "Datasets", "clientes_supermercado_eda_2025.csv")

rng = np.random.default_rng(505)
df = pd.read_csv(ORIGEM)
n = len(df)
idade = df["idade"].to_numpy()

# ---------------------------------------------------------------- canal (nominal), ligado à idade e à cidade
canais = np.array(["Loja", "App", "Site", "WhatsApp"])
jovem = np.clip((50 - idade) / 30, 0, 1)                         # 1 aos 20 anos, 0 a partir dos 50
p = np.column_stack([0.35 + 0.45 * (1 - jovem), 0.10 + 0.40 * jovem, 0.05 + 0.15 * jovem, np.full(n, 0.10)])
perto = df["localidade"].isin(["Aquiraz", "Eusébio"]).to_numpy()
p[perto, 3] += 0.30
p = p / p.sum(axis=1, keepdims=True)
df["canal"] = canais[(p.cumsum(axis=1) > rng.random(n)[:, None]).argmax(axis=1)]

# ---------------------------------------------------------------- frequência de visita (ordinal), ligada à fidelidade
freq = np.array(["Mensal", "Quinzenal", "Semanal", "Diária"])
fiel = (df["fidelidade"] == "Sim").to_numpy()
pf = np.where(fiel[:, None], [0.05, 0.20, 0.50, 0.25], [0.35, 0.35, 0.25, 0.05])
df["frequencia_visita"] = freq[(pf.cumsum(axis=1) > rng.random(n)[:, None]).argmax(axis=1)]

# ---------------------------------------------------------------- app: quem usa dá nota; os outros ficam vazios
df["usa_app"] = np.where((df["canal"] == "App") | (rng.random(n) < 0.18), "Sim", "Não")
sat = df["satisfacao"].map({"Muito insatisfeito": -2, "Insatisfeito": -1, "Neutro": 0, "Satisfeito": 1,
                            "Muito satisfeito": 2}).to_numpy()
nota = np.clip(np.round(3.9 + 0.55 * sat + rng.normal(0, 0.5, n)), 1, 5)
df["nota_app"] = np.where(df["usa_app"] == "Sim", nota, np.nan)

# ---------------------------------------------------------------- tempo na loja: só existe no canal Loja
tempo = 6 + 1.9 * df["itens"].to_numpy() + rng.gamma(2.0, 3.0, n)
df["tempo_loja_min"] = np.where(df["canal"] == "Loja", np.round(tempo, 1), np.nan)

# ---------------------------------------------------------------- pontos do programa: 1 ponto por real (redundante)
df["pontos_programa"] = np.floor(df["valor_gasto"]).astype(int)

# ---------------------------------------------------------------- lacunas desconhecidas e residuais, discrepantes
df.loc[rng.random(n) < 0.09, "renda_mensal"] = np.nan
df.loc[rng.choice(n, 11, replace=False), "localidade"] = np.nan
df.loc[rng.choice(n, 7, replace=False), "pagamento"] = np.nan
ricos = rng.choice(np.flatnonzero(df["renda_mensal"].notna().to_numpy()), 3, replace=False)
df.loc[ricos, "renda_mensal"] = [38500.0, 46200.0, 52900.0]

# ---------------------------------------------------------------- duas compras duplicadas
dup = df.loc[rng.choice(n, 2, replace=False)].copy()
dup["compra_id"] = [n + 1, n + 2]
df = pd.concat([df, dup], ignore_index=True)

COLUNAS = ["compra_id", "data_hora", "idade", "renda_mensal", "itens", "valor_gasto", "pontos_programa", "cupons",
           "variacao_gasto", "tempo_loja_min", "pagamento", "localidade", "canal", "secao_principal",
           "produto_destaque", "satisfacao", "frequencia_visita", "usa_app", "nota_app", "fidelidade"]
df[COLUNAS].to_csv(SAIDA, index=False, encoding="utf-8")
print(f"{SAIDA}: {len(df)} linhas, {len(COLUNAS)} colunas")
