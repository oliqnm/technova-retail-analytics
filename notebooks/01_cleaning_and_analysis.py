"""
TechNova Retail Analytics - Nettoyage, modélisation et analyse
Entrée : data/raw/technova_sales.csv  ->  Sorties : data/clean/*.csv + images/*.png
"""
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN, IMG = ROOT / "data/raw/technova_sales.csv", ROOT / "data/clean", ROOT / "images"

# ---------- 1. CHARGEMENT ----------
# Fichier en latin-1, séparateur ';', décimales avec virgule
df = pd.read_csv(RAW, encoding="latin-1", sep=";", dtype=str)
log = {"lignes_brutes": len(df)}

# ---------- 2. NETTOYAGE ----------
df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
df = df.rename(columns={"qty": "quantity"})
for c in ["category", "product_name", "region", "channel"]:
    df[c] = df[c].str.strip()  # 'Accessoires ' vs 'Accessoires'

log["doublons_supprimes"] = int(df.duplicated().sum())
df = df.drop_duplicates()

df["order_date"] = pd.to_datetime(df["order_date"])
df["quantity"] = df["quantity"].astype(int)
for c in ["unit_price", "unit_cost", "discount"]:
    df[c] = pd.to_numeric(df[c].str.replace(",", ".", regex=False))

log["remises_manquantes"] = int(df["discount"].isna().sum())
df["discount"] = df["discount"].fillna(0)  # hypothèse : pas de remise (documentée dans le README)

# ---------- 3. INDICATEURS ----------
df["is_return"] = df["quantity"] < 0  # quantité négative = retour client
df["revenue"] = df["quantity"] * df["unit_price"] * (1 - df["discount"])
df["cost"] = df["quantity"] * df["unit_cost"]
df["profit"] = df["revenue"] - df["cost"]
df["discount_band"] = (df["discount"] * 100).round().astype(int).astype(str) + "%"
log["retours"] = int(df["is_return"].sum())
log["lignes_propres"] = len(df)

# ---------- 4. MODÈLE EN ÉTOILE (pour Power BI) ----------
dim_product = (df[["product_name", "category", "unit_price", "unit_cost"]]
               .drop_duplicates().sort_values("product_name").reset_index(drop=True))
dim_product.insert(0, "product_id", dim_product.index + 1)

dates = pd.date_range(df.order_date.min(), df.order_date.max())
dim_date = pd.DataFrame({"date": dates})
dim_date["year"] = dim_date.date.dt.year
dim_date["quarter"] = "T" + dim_date.date.dt.quarter.astype(str)
dim_date["month_num"] = dim_date.date.dt.month
dim_date["month"] = dim_date.date.dt.strftime("%Y-%m")
dim_date["weekday"] = dim_date.date.dt.dayofweek + 1

fact = df.merge(dim_product[["product_id", "product_name"]], on="product_name")
fact = fact[["order_id", "order_date", "region", "channel", "product_id",
             "quantity", "discount", "discount_band", "is_return", "revenue", "cost", "profit"]]

CLEAN.mkdir(exist_ok=True)
df.to_csv(CLEAN / "technova_clean.csv", index=False, encoding="utf-8")
fact.to_csv(CLEAN / "fact_sales.csv", index=False, encoding="utf-8")
dim_product.to_csv(CLEAN / "dim_product.csv", index=False, encoding="utf-8")
dim_date.to_csv(CLEAN / "dim_date.csv", index=False, encoding="utf-8")

# ---------- 5. ANALYSE ----------
sales = df[~df.is_return]
ca_brut, ca_retours = sales.revenue.sum(), df[df.is_return].revenue.sum()
kpi = {
    "CA net (après retours)": df.revenue.sum(),
    "CA brut (ventes)": ca_brut,
    "Retours (CA)": ca_retours,
    "Taux de retour (% du CA brut)": -ca_retours / ca_brut,
    "Marge nette": df.profit.sum(),
    "Taux de marge": df.profit.sum() / df.revenue.sum(),
    "Panier moyen": sales.revenue.mean(),
    "Commandes": df.order_id.nunique(),
}
print(log)
print({k: round(v, 3) for k, v in kpi.items()})


def agg(by):
    g = df.groupby(by).agg(ca=("revenue", "sum"), marge=("profit", "sum"))
    g["taux_marge"] = g.marge / g.ca
    return g.sort_values("ca", ascending=False)


by_cat, by_prod, by_reg, by_ch, by_disc = map(
    agg, ["category", "product_name", "region", "channel", "discount_band"])
by_month = df.groupby(df.order_date.dt.to_period("M")).agg(ca=("revenue", "sum"), marge=("profit", "sum"))
for n, t in {"cat": by_cat, "prod": by_prod, "reg": by_reg, "ch": by_ch, "disc": by_disc}.items():
    print("\n", n)
    print(t.round(3))

# ---------- 6. GRAPHIQUES ----------
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
BLUE, ORANGE, GREY = "#2F5D8A", "#E07B39", "#9AA5B1"
IMG.mkdir(exist_ok=True)

fig, ax = plt.subplots(figsize=(9, 4.5))
x = by_month.index.astype(str)
ax.plot(x, by_month.ca / 1e3, color=BLUE, marker="o", label="CA")
ax.plot(x, by_month.marge / 1e3, color=ORANGE, marker="o", label="Marge")
ax.set_xticks(range(0, len(x), 2))
ax.set_xticklabels(x[::2], rotation=45)
ax.set_ylabel("k€")
ax.set_title("Évolution mensuelle du CA et de la marge")
ax.legend()
plt.tight_layout()
plt.savefig(IMG / "01_evolution_mensuelle.png", dpi=150)
plt.close()

fig, ax = plt.subplots(figsize=(9, 4.5))
c = by_cat.sort_values("ca")
ax.barh(c.index, c.ca / 1e3, color=GREY, label="CA (k€)")
ax.barh(c.index, c.marge / 1e3, color=BLUE, label="Marge (k€)")
for i, (ca, m) in enumerate(zip(c.ca, c.taux_marge)):
    ax.text(ca / 1e3 + 8, i, f"{m:.0%}", va="center", color=ORANGE, fontweight="bold")
ax.set_title("CA, marge et taux de marge par catégorie")
ax.legend(loc="lower right")
plt.tight_layout()
plt.savefig(IMG / "02_categories.png", dpi=150)
plt.close()

fig, ax = plt.subplots(figsize=(8, 4.5))
d = by_disc.sort_index(key=lambda s: s.str.rstrip("%").astype(int))
ax.bar(d.index, d.taux_marge * 100, color=[BLUE if v > .3 else ORANGE for v in d.taux_marge])
for i, v in enumerate(d.taux_marge):
    ax.text(i, v * 100 + .7, f"{v:.0%}", ha="center")
ax.set_ylabel("Taux de marge (%)")
ax.set_xlabel("Remise accordée")
ax.set_title("Plus la remise est forte, plus la marge s'effondre")
plt.tight_layout()
plt.savefig(IMG / "03_remises_vs_marge.png", dpi=150)
plt.close()

fig, ax = plt.subplots(figsize=(7.5, 6))
p = by_prod
ax.scatter(p.ca / 1e3, p.taux_marge * 100, s=p.marge / 800, color=BLUE, alpha=.7)
for n, r in p.iterrows():
    ax.annotate(n, (r.ca / 1e3, r.taux_marge * 100), fontsize=7, xytext=(4, 4), textcoords="offset points")
ax.set_xlabel("CA (k€)")
ax.set_ylabel("Taux de marge (%)")
ax.set_title("Produits : volume vs rentabilité (taille = marge €)")
plt.tight_layout()
plt.savefig(IMG / "04_produits_ca_vs_marge.png", dpi=150)
plt.close()

fig, axs = plt.subplots(1, 2, figsize=(11, 4))
axs[0].bar(by_reg.index, by_reg.ca / 1e3, color=BLUE)
axs[0].set_title("CA par région (k€)")
axs[0].set_xticks(range(len(by_reg)))
axs[0].set_xticklabels(by_reg.index, rotation=30, ha="right", fontsize=8)
axs[1].bar(by_ch.index, by_ch.ca / 1e3, color=ORANGE)
axs[1].set_title("CA par canal (k€)")
plt.tight_layout()
plt.savefig(IMG / "05_regions_canaux.png", dpi=150)
plt.close()
print("OK")

# ---------- 7. EXPORT FORMAT FRANÇAIS POUR POWER BI ----------
PBI = ROOT / "data/powerbi"
PBI.mkdir(exist_ok=True)
for name, t in {"fact_sales": fact, "dim_product": dim_product, "dim_date": dim_date, "technova_clean": df}.items():
    t = t.copy()
    if "is_return" in t:
        t["is_return"] = t["is_return"].astype(int)  # 1 = retour, 0 = vente
    t.to_csv(PBI / f"{name}.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
