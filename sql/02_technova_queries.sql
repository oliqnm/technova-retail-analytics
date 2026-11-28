-- TechNova Retail Analytics : requêtes d'analyse (PostgreSQL)
-- Tables : fact_sales, dim_product, dim_date (générées par 01_cleaning_and_analysis.py)

-- 0. Chargement
CREATE TABLE dim_product (product_id INT PRIMARY KEY, product_name TEXT, category TEXT, unit_price NUMERIC, unit_cost NUMERIC);
CREATE TABLE dim_date (date DATE PRIMARY KEY, year INT, quarter TEXT, month_num INT, month TEXT, weekday INT);
CREATE TABLE fact_sales (
  order_id TEXT PRIMARY KEY, order_date DATE REFERENCES dim_date(date), region TEXT, channel TEXT,
  product_id INT REFERENCES dim_product(product_id), quantity INT, discount NUMERIC, discount_band TEXT,
  is_return BOOLEAN, revenue NUMERIC, cost NUMERIC, profit NUMERIC);
-- \copy dim_product FROM 'data/clean/dim_product.csv' CSV HEADER; (idem dim_date, fact_sales)

-- 1. KPI globaux
SELECT ROUND(SUM(revenue))                                         AS ca_net,
       ROUND(SUM(profit))                                          AS marge,
       ROUND(100 * SUM(profit) / SUM(revenue), 1)                  AS taux_marge_pct,
       COUNT(*)                                                    AS commandes,
       ROUND(AVG(revenue) FILTER (WHERE NOT is_return), 0)         AS panier_moyen
FROM fact_sales;

-- 2. Rentabilité par catégorie : le CA ne dit pas tout
SELECT p.category,
       ROUND(SUM(f.revenue))                              AS ca,
       ROUND(SUM(f.profit))                               AS marge,
       ROUND(100 * SUM(f.profit) / SUM(f.revenue), 1)     AS taux_marge_pct,
       ROUND(100 * SUM(f.revenue) / SUM(SUM(f.revenue)) OVER (), 1) AS part_ca_pct,
       ROUND(100 * SUM(f.profit)  / SUM(SUM(f.profit))  OVER (), 1) AS part_marge_pct
FROM fact_sales f JOIN dim_product p USING (product_id)
GROUP BY p.category ORDER BY ca DESC;

-- 3. Impact des remises sur la marge
SELECT discount_band,
       COUNT(*)                                           AS lignes,
       ROUND(SUM(revenue))                                AS ca,
       ROUND(100 * SUM(profit) / SUM(revenue), 1)         AS taux_marge_pct
FROM fact_sales
GROUP BY discount_band ORDER BY discount_band;

-- 4. Évolution mensuelle + variation vs même mois N-1 (fonction de fenêtre)
WITH m AS (
  SELECT d.month, d.year, SUM(f.revenue) AS ca
  FROM fact_sales f JOIN dim_date d ON d.date = f.order_date
  GROUP BY d.month, d.year)
SELECT month, ROUND(ca) AS ca,
       ROUND(100 * (ca - LAG(ca, 12) OVER (ORDER BY month)) / NULLIF(LAG(ca, 12) OVER (ORDER BY month), 0), 1) AS var_vs_n1_pct
FROM m ORDER BY month;

-- 5. Top 3 produits par région (CTE + RANK)
WITH r AS (
  SELECT f.region, p.product_name, SUM(f.revenue) AS ca,
         RANK() OVER (PARTITION BY f.region ORDER BY SUM(f.revenue) DESC) AS rang
  FROM fact_sales f JOIN dim_product p USING (product_id)
  GROUP BY f.region, p.product_name)
SELECT region, rang, product_name, ROUND(ca) AS ca FROM r WHERE rang <= 3 ORDER BY region, rang;

-- 6. Retours clients par catégorie
SELECT p.category,
       COUNT(*) FILTER (WHERE f.is_return)                                  AS lignes_retour,
       ROUND(100.0 * COUNT(*) FILTER (WHERE f.is_return) / COUNT(*), 2)     AS taux_retour_pct,
       ROUND(-SUM(f.revenue) FILTER (WHERE f.is_return))                    AS ca_perdu
FROM fact_sales f JOIN dim_product p USING (product_id)
GROUP BY p.category ORDER BY ca_perdu DESC;

-- 7. Produits à faible rentabilité malgré un fort CA (marge < 25 % et CA > 250 k€)
SELECT p.product_name, ROUND(SUM(f.revenue)) AS ca, ROUND(100 * SUM(f.profit) / SUM(f.revenue), 1) AS taux_marge_pct
FROM fact_sales f JOIN dim_product p USING (product_id)
GROUP BY p.product_name
HAVING SUM(f.revenue) > 250000 AND SUM(f.profit) / SUM(f.revenue) < 0.25;
