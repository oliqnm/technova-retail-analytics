# Power BI : modèle, mesures DAX et pages du rapport

## 1. Import (Power Query)
Obtenir les données > Texte/CSV : les fichiers du dossier `data/powerbi/` (séparateur `;`, virgule décimale, origine UTF-8).
Vérifier les types (dates en Date, `revenue`/`cost`/`profit`/`discount` en Nombre décimal, `is_return` en Nombre entier : 1 = retour, 0 = vente). Marquer `dim_date` comme table de dates.

## 2. Modèle en étoile (relations 1 → *)
- `dim_product[product_id]` → `fact_sales[product_id]`
- `dim_date[date]` → `fact_sales[order_date]`

## 3. Mesures DAX (table `_Mesures`)
```dax
CA Net = SUM ( fact_sales[revenue] )

CA Brut = CALCULATE ( [CA Net], fact_sales[is_return] = 0 )

CA Retours = - CALCULATE ( [CA Net], fact_sales[is_return] = 1 )

Marge = SUM ( fact_sales[profit] )

Taux de Marge = DIVIDE ( [Marge], [CA Net] )

Nb Commandes = DISTINCTCOUNT ( fact_sales[order_id] )

Panier Moyen = DIVIDE ( [CA Brut], CALCULATE ( [Nb Commandes], fact_sales[is_return] = 0 ) )

Taux de Retour = DIVIDE ( [CA Retours], [CA Brut] )

CA N-1 = CALCULATE ( [CA Net], SAMEPERIODLASTYEAR ( dim_date[date] ) )

Var CA vs N-1 % = DIVIDE ( [CA Net] - [CA N-1], [CA N-1] )

Part du CA % = DIVIDE ( [CA Net], CALCULATE ( [CA Net], ALL ( dim_product ) ) )

Part de Marge % = DIVIDE ( [Marge], CALCULATE ( [Marge], ALL ( dim_product ) ) )

CA Remisé % =
DIVIDE ( CALCULATE ( [CA Net], fact_sales[discount] > 0 ), [CA Net] )

Rang Produit = RANKX ( ALL ( dim_product[product_name] ), [Marge], , DESC )
```

## 4. Pages du rapport
**Page 1 - Vue d'ensemble** : cartes (CA Net, Marge, Taux de Marge, Panier Moyen, Taux de Retour) ; courbe CA + Marge par mois ; barres CA par région ; segments Année / Canal / Catégorie.
**Page 2 - Rentabilité** : barres Taux de Marge par catégorie ; nuage de points (axe X = CA, axe Y = Taux de Marge, taille = Marge, détail = produit) ; histogramme Taux de Marge par tranche de remise (`discount_band`) ; matrice Région x Catégorie en mise en forme conditionnelle.
**Page 3 - Retours & recommandations** : CA Retours par catégorie ; zone de texte avec 3 recommandations.

Conseils : thème sobre (2 couleurs), titres qui énoncent le message ("Les remises à 25 % divisent le taux de marge par 2"), infobulles activées, capture d'écran de chaque page pour le portfolio.
