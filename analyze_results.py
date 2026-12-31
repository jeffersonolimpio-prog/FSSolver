#!/usr/bin/env python3
import pandas as pd

df = pd.read_csv("resultados_tardiness.csv")
df["tardiness"] = pd.to_numeric(df["tardiness"], errors="coerce")
df = df.dropna(subset=["tardiness"])

# Nomes dos construtores
nomes = {
    0: "IGA07 (constructTT)",
    1: "IT1",
    2: "IT2",
    3: "FRB5",
    4: "FRB5_IT1",
    5: "FRB5_IT2",
    6: "repeatedConstrTT",
    7: "BeamSearch (w=10)",
}
df["algoritmo"] = df["dv01"].map(nomes)

# Ranking geral: media do tardiness por algoritmo (media de todas as instancias/seeds)
ranking = df.groupby("algoritmo")["tardiness"].agg(["mean", "std", "min", "max", "count"]).round(2)
ranking = ranking.sort_values("mean")
print("\n=== RANKING GERAL (menor tardiness medio = melhor) ===")
print(ranking)

# Melhor algoritmo por instancia
print("\n=== MELHOR ALGORITMO POR INSTANCIA ===")
best_per_inst = df.groupby(["instancia", "algoritmo"])["tardiness"].mean().reset_index()
best_per_inst = best_per_inst.loc[best_per_inst.groupby("instancia")["tardiness"].idxmin()]
print(best_per_inst[["instancia", "algoritmo", "tardiness"]].to_string(index=False))

# Quantas vezes cada algoritmo foi o melhor
print("\n=== VITORIAS (quantas instancias cada algoritmo ganhou) ===")
print(best_per_inst["algoritmo"].value_counts())

# Salva tabelas
ranking.to_csv("ranking_geral.csv")
best_per_inst.to_csv("melhor_por_instancia.csv")
print("\nSalvos: ranking_geral.csv, melhor_por_instancia.csv")