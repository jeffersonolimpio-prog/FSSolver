#!/usr/bin/env python3
"""Gera figuras para o estudo dirigido a partir de resultados_study.csv."""
import pandas as pd, numpy as np
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

NOMES = {0:"IGA07", 3:"FRB5", 4:"FRB5_IT1", 7:"BeamSearch"}
OUT = Path("figuras_study"); OUT.mkdir(exist_ok=True)

df = pd.read_csv("resultados_study.csv")
df["tardiness"] = pd.to_numeric(df["tardiness"], errors="coerce")
df = df.dropna(subset=["tardiness"])
df["algoritmo"] = df["dv01"].map(NOMES)

# --- RDI por instancia (0=melhor, 100=pior) ---
rows = []
for inst, g in df.groupby("instancia"):
    vmin, vmax = g["tardiness"].min(), g["tardiness"].max()
    d = vmax - vmin
    for _, r in g.iterrows():
        rows.append({**r.to_dict(), "rdi": ((r["tardiness"]-vmin)/d*100) if d>0 else 0.0})
df_rdi = pd.DataFrame(rows)
df_rdi.to_csv(OUT/"rdi.csv", index=False)

# 1) Boxplot tardiness por algoritmo (todas as instancias)
fig, ax = plt.subplots(figsize=(10, 5))
df_rdi.boxplot(column="rdi", by="algoritmo", ax=ax)
ax.set_title("Distribuição de RDI por algoritmo (menor = melhor)")
ax.set_ylabel("RDI (%)"); ax.set_xlabel("Algoritmo")
plt.suptitle(""); plt.tight_layout()
plt.savefig(OUT/"boxplot_rdi.png", dpi=150); plt.close()

# 2) Bar chart media RDI por algoritmo
m = df_rdi.groupby("algoritmo")["rdi"].mean().sort_values()
fig, ax = plt.subplots(figsize=(8, 5))
m.plot(kind="bar", ax=ax, color="steelblue")
ax.set_title("RDI médio por algoritmo (menor = melhor)")
ax.set_ylabel("RDI médio (%)"); ax.set_xlabel("")
for i, v in enumerate(m.values):
    ax.text(i, v+0.5, f"{v:.1f}", ha="center")
plt.tight_layout()
plt.savefig(OUT/"bar_mean_rdi.png", dpi=150); plt.close()

# 3) Heatmap instancia x algoritmo (RDI medio)
pivot = df_rdi.pivot_table(index="instancia", columns="algoritmo",
                           values="rdi", aggfunc="mean")
fig, ax = plt.subplots(figsize=(10, 6))
im = ax.imshow(pivot.values, cmap="RdYlGn_r", aspect="auto")
ax.set_xticks(range(len(pivot.columns))); ax.set_xticklabels(pivot.columns, rotation=45)
ax.set_yticks(range(len(pivot.index))); ax.set_yticklabels(pivot.index)
for i in range(pivot.shape[0]):
    for j in range(pivot.shape[1]):
        ax.text(j, i, f"{pivot.values[i,j]:.0f}", ha="center", va="center", fontsize=8)
plt.colorbar(im, ax=ax, label="RDI (%)")
ax.set_title("RDI por instância × algoritmo (menor = melhor)")
plt.tight_layout()
plt.savefig(OUT/"heatmap_rdi.png", dpi=150); plt.close()

# 4) Boxplot tardiness por instancia (mostra dispersao entre seeds)
fig, ax = plt.subplots(figsize=(12, 6))
df.boxplot(column="tardiness", by="instancia", ax=ax)
ax.set_title("Distribuição de tardiness por instância")
ax.set_ylabel("Tardiness"); ax.set_xlabel("")
plt.suptitle(""); plt.tight_layout()
plt.savefig(OUT/"boxplot_tardiness_por_inst.png", dpi=150); plt.close()

# 5) Vitorias com empates (pontuacao dividida)
pts = {}
for inst, g in df.groupby("instancia"):
    mm = g.groupby("algoritmo")["tardiness"].mean()
    vmin = mm.min()
    winners = mm[mm == vmin].index.tolist()
    for w in winners:
        pts[w] = pts.get(w, 0) + 1.0/len(winners)
fig, ax = plt.subplots(figsize=(8, 5))
s = pd.Series(pts).sort_values(ascending=False)
s.plot(kind="bar", ax=ax, color="darkgreen")
ax.set_title("Vitórias com empates (pontuação dividida)")
ax.set_ylabel("Pontos"); ax.set_xlabel("")
for i, v in enumerate(s.values):
    ax.text(i, v+0.05, f"{v:.1f}", ha="center")
plt.tight_layout()
plt.savefig(OUT/"vitórias_empate.png", dpi=150); plt.close()

# 6) Rank plot (media de ranks por instancia)
ranks = []
for inst, g in df.groupby("instancia"):
    mm = g.groupby("algoritmo")["tardiness"].mean()
    r = mm.rank()
    for a, rv in r.items():
        ranks.append({"instancia": inst, "algoritmo": a, "rank": rv})
df_rank = pd.DataFrame(ranks)
mean_rank = df_rank.groupby("algoritmo")["rank"].mean().sort_values()
fig, ax = plt.subplots(figsize=(8, 5))
mean_rank.plot(kind="bar", ax=ax, color="purple")
ax.set_title("Rank médio por instância (menor = melhor)")
ax.set_ylabel("Rank médio"); ax.set_xlabel("")
for i, v in enumerate(mean_rank.values):
    ax.text(i, v+0.02, f"{v:.2f}", ha="center")
plt.tight_layout()
plt.savefig(OUT/"rank_medio.png", dpi=150); plt.close()

print(f"[OK] Figuras salvas em {OUT}/")
print("\nResumo RDI médio:")
print(df_rdi.groupby("algoritmo")["rdi"].mean().round(2).sort_values().to_string())
print("\nVitórias com empate:")
for a, p in sorted(pts.items(), key=lambda x: -x[1]):
    print(f"  {a:12s}: {p:.2f}")