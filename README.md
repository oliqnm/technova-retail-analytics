# TechNova Retail Analytics
**Analyse de la rentabilité d'un distributeur multicanal de produits tech (2024-2025)**
*Python · SQL (PostgreSQL) · Power BI · DAX*

## Contexte et objectif
TechNova vend 15 produits tech (ordinateurs, smartphones, audio, accessoires...) dans 5 régions françaises via 3 canaux (magasin, site web, marketplace). Question posée : **où l'entreprise gagne-t-elle réellement de l'argent, et qu'est-ce qui érode sa marge ?**

## Données
7 402 lignes de commande brutes (01/2024 - 12/2025) : date, région, canal, produit, catégorie, quantité, prix unitaire, coût unitaire, remise. Source : *à compléter (Kaggle / jeu fourni)*.

## 1. Nettoyage des données (Python / pandas)
| Problème détecté | Traitement |
|---|---|
| Fichier en latin-1, séparateur `;`, décimales à virgule | Lecture avec encodage et séparateur adaptés, conversion numérique |
| En-têtes incohérents (`Qty `, `Order Date`) | Normalisation en snake_case |
| 40 doublons exacts (même `order_id`) | Suppression |
| Espaces parasites dans `category` (`Accessoires ` / `Accessoires`) créant de faux doublons de catégories | `str.strip()` |
| 221 remises manquantes | Remplacées par 0 % (hypothèse : absence de remise) |
| 110 quantités négatives | Interprétées comme des **retours clients** : isolées dans `is_return` et conservées dans le CA net |

Résultat : 7 362 lignes propres, modèle en étoile (`fact_sales`, `dim_product`, `dim_date`).

## 2. Résultats clés
- **CA net : 2,79 M€ · Marge : 970 k€ (34,8 %)** · 7 362 commandes · panier moyen 391 €.
- **Activité stable** : CA 2024 = 1,40 M€ vs 2025 = 1,39 M€ (-1,2 %), marge quasi identique.
- **Le CA masque la rentabilité** : ordinateurs + smartphones = **49,5 % du CA mais 30,3 % de la marge** ; accessoires + audio + objets connectés = 37,1 % du CA mais **58,7 % de la marge**.
- **Les remises détruisent la valeur** : taux de marge de 40,4 % sans remise contre 20,9 % à 25 % de remise. 54,5 % du CA est réalisé avec une remise.
- **Produits à surveiller** : PC de bureau Station (14,5 % de marge) et Ordinateur portable Pro 15 (18,3 %).
- **Retours** : 110 lignes (1,5 %), soit 50 k€ (1,8 % du CA brut).
- **Géographie / canaux** : l'Île-de-France pèse 36 % du CA ; les taux de marge sont homogènes entre régions et canaux (34-36 %).

## 3. Dashboard Power BI (3 pages)
Modèle en étoile (`fact_sales`, `dim_product`, `dim_date`), mesures DAX (CA, marge, taux de marge, panier moyen, taux de retour, parts du CA et de la marge) et segments synchronisés (année, canal, catégorie). Fichier : `powerbi/technova_dashboard.pbix`.

**Page 1 - Vue d'ensemble** : indicateurs clés, évolution mensuelle (pic en novembre-décembre) et CA par région.
![Vue d'ensemble](images/dashboard_1_vue_ensemble.png)

**Page 2 - Rentabilité** : taux de marge par catégorie, poids dans le CA et dans la marge, effet des remises, produits à fort CA et faible marge.
![Rentabilité](images/dashboard_2_rentabilite.png)

**Page 3 - Retours et recommandations** : CA perdu par catégorie et plan d'action.
![Retours et recommandations](images/dashboard_3_retours.png)

## 4. Recommandations
1. **Plafonner les remises** sur les catégories à faible marge (ordinateurs, smartphones) : à 25 %, la marge tombe à 21 % en moyenne.
2. **Développer la vente additionnelle** d'accessoires et d'audio à chaque achat d'un ordinateur ou smartphone (marges de 53 % à 66 %).
3. **Réviser le prix ou le coût d'achat** du PC de bureau Station et du Pro 15.
4. **Limites** : pas de coûts de livraison, commissions marketplace ni charges fixes dans les données : la marge est une marge brute produit.

## Structure du dépôt
```
data/raw/        données brutes
data/clean/      données nettoyées + modèle en étoile (format international, pour Python et SQL)
data/powerbi/    mêmes tables au format français (séparateur ;, virgule décimale) pour Power BI
notebooks/       01_cleaning_and_analysis.py, 01_technova_analysis.ipynb
sql/             02_technova_queries.sql
powerbi/         03_dax_measures.md, technova_dashboard.pbix
images/          graphiques et captures du dashboard
```

## Lancer le projet
```bash
pip install pandas matplotlib
python notebooks/01_cleaning_and_analysis.py
```

---
# Post LinkedIn (à adapter)
J'ai analysé 2 ans de ventes d'un distributeur tech fictif multicanal (7 400 commandes) avec Python, SQL et Power BI. Ce que j'en retiens :

📊 Le chiffre d'affaires ne dit pas où se crée la valeur : ordinateurs et smartphones font 50 % du CA mais seulement 30 % de la marge. Accessoires, audio et objets connectés font 37 % du CA pour 59 % de la marge.

🏷️ Les remises érodent la rentabilité : 40 % de marge sans remise, 21 % avec 25 % de remise.

🧹 Côté données : encodage, doublons, catégories en double à cause d'espaces invisibles, remises manquantes et retours codés en quantités négatives.

✅ Mes recommandations : plafonner les remises sur les produits à faible marge, pousser la vente additionnelle d'accessoires, revoir le pricing de deux produits.

📈 Un dashboard Power BI en 3 pages : vue d'ensemble, rentabilité, retours.

Stack : Python (pandas), SQL (CTE, fonctions de fenêtre), Power BI (modèle en étoile, DAX).
🔗 Code et rapport : [lien GitHub]

#DataAnalytics #PowerBI #SQL #Python #BusinessIntelligence #Retail

---
# Ligne pour le CV
**TechNova Retail Analytics** | Python, SQL, Power BI, DAX : nettoyage de 7 400 lignes de ventes, modèle en étoile, dashboard 3 pages, identification de leviers de marge (remises, mix produit) avec recommandations métier.
