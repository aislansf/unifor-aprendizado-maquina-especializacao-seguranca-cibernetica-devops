"""Gera as bases do notebook 06 (Introdução ao aprendizado de máquina: classificação e predição).

Datasets/clientes_supermercado_abandono_2025.csv
   2.000 clientes do supermercado, um por linha, com o comportamento de janeiro a setembro de 2025
   e o rótulo `abandonou`: o cliente deixou de comprar no último trimestre (Sim/Não)?
   A base já vem limpa (as aulas 03 a 05 cuidaram disso): sem lacunas, sem duplicatas.
   O abandono depende, de propósito, de:

   - dias_ultima_compra: quanto mais tempo sem comprar, mais risco (o sinal mais forte);
   - visitas_mes: quem vem mais vezes abandona menos;
   - reclamacoes: cada reclamação aumenta o risco;
   - satisfacao (ordinal): satisfeitos ficam;
   - fidelidade: quem está no programa abandona menos;
   - cupons_usados: um pouco de proteção;
   - canal Site: um pouco mais de risco (concorrência a um clique);
   - idade, renda_mensal, ticket_medio, localidade e pagamento: quase nada (ruído que o modelo
     precisa aprender a ignorar).

Datasets/clientes_supermercado_novos_2025.csv
   6 clientes novos, SEM o rótulo: são os "e-mails novos" do slide de predição. O modelo treinado
   dá a probabilidade de abandono de cada um. Uns ficam longe da fronteira (certeza alta) e outros
   perto (certeza baixa).

Uso (na raiz do repositório):
    python tools/datasets/gerar_clientes_abandono_2025.py
"""
import os

import numpy as np
import pandas as pd

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SAIDA = os.path.join(RAIZ, "Datasets", "clientes_supermercado_abandono_2025.csv")
SAIDA_NOVOS = os.path.join(RAIZ, "Datasets", "clientes_supermercado_novos_2025.csv")

rng = np.random.default_rng(606)
n = 2000

CIDADES = ["Fortaleza", "Caucaia", "Maracanaú", "Eusébio", "Aquiraz"]
PESOS_CIDADE = [0.55, 0.15, 0.14, 0.09, 0.07]
PAGAMENTOS = ["Pix", "Débito", "Crédito", "Dinheiro"]
PESOS_PAG = [0.38, 0.27, 0.28, 0.07]
SATISFACAO = ["Muito insatisfeito", "Insatisfeito", "Neutro", "Satisfeito", "Muito satisfeito"]

# ---------------------------------------------------------------- perfil
idade = np.clip(np.round(rng.normal(42, 13, n)), 18, 80).astype(int)
renda = np.round(np.clip(rng.lognormal(np.log(3800), 0.45, n), 1412, 25000), -1)
localidade = rng.choice(CIDADES, n, p=PESOS_CIDADE)
pagamento = rng.choice(PAGAMENTOS, n, p=PESOS_PAG)

jovem = np.clip((50 - idade) / 30, 0, 1)
p_canal = np.column_stack([0.45 + 0.35 * (1 - jovem), 0.10 + 0.35 * jovem, 0.05 + 0.20 * jovem, np.full(n, 0.10)])
p_canal /= p_canal.sum(axis=1, keepdims=True)
canais = np.array(["Loja", "App", "Site", "WhatsApp"])
canal = canais[(p_canal.cumsum(axis=1) > rng.random(n)[:, None]).argmax(axis=1)]
usa_app = np.where((canal == "App") | (rng.random(n) < 0.20), "Sim", "Não")

fidelidade = np.where(rng.random(n) < 0.42, "Sim", "Não")
fiel = fidelidade == "Sim"

# ---------------------------------------------------------------- comportamento
visitas_mes = np.clip(np.round(rng.gamma(3.0, 1.4, n) + 1.2 * fiel), 1, 20).astype(int)
ticket = np.round(np.clip(rng.lognormal(np.log(95 + 0.004 * renda), 0.35, n), 18, 900), 2)
cupons = np.clip(rng.poisson(0.8 + 1.6 * fiel + 0.15 * visitas_mes), 0, 15)
reclamacoes = rng.poisson(0.45, n)
sat_score = np.clip(np.round(0.4 + 0.35 * fiel - 0.55 * reclamacoes + rng.normal(0, 0.95, n)), -2, 2).astype(int)
satisfacao = np.array(SATISFACAO)[sat_score + 2]

# quem vai abandonar já vinha sumindo: o risco latente puxa os dias sem comprar para cima
risco = (-0.45 * (visitas_mes - 4) + 0.55 * reclamacoes - 0.45 * sat_score - 0.85 * fiel
         - 0.12 * cupons + 0.45 * (canal == "Site") + rng.normal(0, 0.5, n))
dias = np.clip(np.round(rng.gamma(2.0, 6.0, n) * np.exp(0.38 * risco)), 0, 120).astype(int)

# ---------------------------------------------------------------- rótulo
z = (-1.5 + 0.13 * (np.minimum(dias, 60) - 15) + 1.3 * risco + rng.normal(0, 0.3, n))
p_abandono = 1 / (1 + np.exp(-z))
abandonou = np.where(rng.random(n) < p_abandono, "Sim", "Não")

df = pd.DataFrame({
    "cliente_id": np.arange(1, n + 1),
    "idade": idade,
    "renda_mensal": renda,
    "localidade": localidade,
    "canal": canal,
    "pagamento": pagamento,
    "usa_app": usa_app,
    "fidelidade": fidelidade,
    "visitas_mes": visitas_mes,
    "ticket_medio": ticket,
    "cupons_usados": cupons,
    "reclamacoes": reclamacoes,
    "dias_ultima_compra": dias,
    "satisfacao": satisfacao,
    "abandonou": abandonou,
})
df.to_csv(SAIDA, index=False)

# ---------------------------------------------------------------- clientes novos (sem rótulo)
novos = pd.DataFrame([
    # A: sumiu há dois meses, reclamou e está insatisfeito -> longe da fronteira, lado do abandono
    (2001, 34, 3200.0, "Caucaia", "Site", "Crédito", "Não", "Não", 1, 88.40, 0, 2, 64, "Insatisfeito"),
    # B: vem toda semana, é fiel e satisfeito -> longe da fronteira, lado de quem fica
    (2002, 51, 5100.0, "Fortaleza", "Loja", "Pix", "Sim", "Sim", 9, 142.90, 5, 0, 2, "Muito satisfeito"),
    # C: sinais misturados -> perto da fronteira
    (2003, 29, 2600.0, "Maracanaú", "App", "Pix", "Sim", "Não", 3, 74.20, 1, 1, 24, "Neutro"),
    # D: fiel, mas reclamou e sumiu há um mês
    (2004, 45, 4300.0, "Eusébio", "WhatsApp", "Débito", "Não", "Sim", 3, 118.00, 2, 1, 30, "Insatisfeito"),
    # E: vem pouco, mas compra há poucos dias e está satisfeita
    (2005, 62, 6800.0, "Aquiraz", "Loja", "Dinheiro", "Não", "Não", 2, 210.50, 0, 0, 6, "Satisfeito"),
    # F: muitas visitas, sem reclamação, compra pelo site
    (2006, 23, 2100.0, "Fortaleza", "Site", "Pix", "Sim", "Não", 6, 56.30, 2, 0, 9, "Neutro"),
], columns=[c for c in df.columns if c != "abandonou"])
novos.to_csv(SAIDA_NOVOS, index=False)

print(f"{SAIDA}: {len(df)} clientes, abandono de {np.mean(abandonou == 'Sim'):.1%}")
print(f"{SAIDA_NOVOS}: {len(novos)} clientes novos, sem rótulo")
