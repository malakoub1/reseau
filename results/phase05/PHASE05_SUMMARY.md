# AI-WiNet — Phase 05 · Explicabilité des modèles

## 1. Méthode et contrôles

Les deux XGBoost verrouillés et les prédictions définitives de phase 04 ont été reproduits à partir des 23 variables et d’un historique disponible jusqu’au relevé courant. Les empreintes sont identiques avant et après l’analyse. Le module réutilisable calcule TreeSHAP via les contributions exactes de XGBoost, selon les chemins et la couverture des arbres. SHAP 0.54.1 importé. Classifieur · 123 origines vérifiées, écart maximal 0. Régresseur · 166 origines vérifiées, écart maximal 0. [API XGBoost](https://xgboost.readthedocs.io/en/stable/python/python_api.html)

Le classifieur décompose le log-odds de la classe positive. Sa base vaut **-0.117104** et la sigmoïde de la somme base plus contributions reconstruit le score probabiliste non recalibré. Une contribution en log-odds ne se lit pas en points de probabilité. La base du régresseur vaut **6174.261**, dans l’unité source du PRB UL, comme ses contributions et sa prévision. Les bases sont des termes du booster sous cette convention TreeSHAP.

| population | n | base_min | base_max | erreur_max_sortie_additive | erreur_max_prediction | tolerance_echelle_additive | tolerance_prediction |
| --- | --- | --- | --- | --- | --- | --- | --- |
| classification_train | 610.0 | -0.117104061 | -0.117104061 | 2.719e-06 | 1.58e-07 | 1e-05 | 2e-06 |
| classification_test | 123.0 | -0.117104061 | -0.117104061 | 1.992e-06 | 1.65e-07 | 1e-05 | 2e-06 |
| regression_train | 771.0 | 6174.260742188 | 6174.260742188 | 0.004781485 | 0.004781485 | 0.015 | 0.015 |
| regression_test | 166.0 | 6174.260742188 | 6174.260742188 | 0.005112171 | 0.005112171 | 0.015 | 0.015 |

## 2. Classements et direction des influences

Les classements sont calculés séparément par population. La moyenne de |SHAP| mesure l’amplitude. Les moyennes signées par quartile décrivent la direction pour des valeurs basses ou hautes dans le bloc. Une direction peut varier selon les interactions et ne définit pas un effet monotone.

### Classification · log-odds

| bloc | rang_importance | variable | moyenne_shap_absolu | shap_moyen_valeurs_basses | shap_moyen_valeurs_hautes |
| --- | --- | --- | --- | --- | --- |
| test | 1 | throughput_ul | 0.8399 | -1.5083 | 0.9207 |
| test | 2 | prb_ul_slope_5 | 0.5578 | -0.9816 | 0.3653 |
| test | 3 | prb_ul_mean_20 | 0.5565 | 0.3769 | -1.5055 |
| test | 4 | prb_ul_lag_20 | 0.4277 | 0.8747 | -0.4398 |
| test | 5 | prb_ul_std_20 | 0.4167 | -0.5737 | 0.3669 |
| train | 1 | throughput_ul | 0.8722 | -1.5641 | 0.9276 |
| train | 2 | prb_ul_slope_5 | 0.5323 | -0.9082 | 0.3822 |
| train | 3 | prb_ul_mean_20 | 0.5209 | 0.5123 | -1.2528 |
| train | 4 | prb_ul_lag_20 | 0.4742 | 0.8599 | -0.6386 |
| train | 5 | prb_ul_std_20 | 0.4305 | -0.7618 | 0.3503 |

### Régression · unité source PRB UL

| bloc | rang_importance | variable | moyenne_shap_absolu | shap_moyen_valeurs_basses | shap_moyen_valeurs_hautes |
| --- | --- | --- | --- | --- | --- |
| test | 1 | prb_ul_std_20 | 788.65 | -1434.753 | 863.385 |
| test | 2 | prb_ul_slope_5 | 387.833 | -731.938 | 345.797 |
| test | 3 | volume_dl_mean_10 | 347.264 | -275.378 | 509.497 |
| test | 4 | throughput_ul | 288.677 | -339.249 | 490.336 |
| test | 5 | prb_ul | 223.305 | -289.339 | 282.033 |
| train | 1 | prb_ul_std_20 | 817.628 | -1573.186 | 773.747 |
| train | 2 | prb_ul_slope_5 | 385.475 | -767.53 | 320.207 |
| train | 3 | volume_dl_mean_10 | 332.663 | -266.575 | 487.214 |
| train | 4 | prb_ul_mean_20 | 281.185 | 372.236 | -456.617 |
| train | 5 | throughput_ul | 276.74 | -392.73 | 418.888 |

Le top 5 du test compte 3 variables communes (prb_ul_slope_5, prb_ul_std_20, throughput_ul). Les amplitudes des deux modèles sont exprimées dans des échelles différentes. Les comparaisons entre modèles portent sur les rangs et familles de variables. Les retards, moyennes et écarts-types résument l’évolution et la variabilité de la charge radio. Les PRB UL et DL décrivent l’usage des ressources par direction. Débit et délai RLC DL sont des indicateurs de QoS et leur contribution dépend du contexte appris. Un rang faible peut découler de la redondance entre KPI et ne renseigne pas à lui seul sur leur utilité physique.

En classification, la contribution moyenne du débit UL vaut -1.51 log-odds dans le quartile inférieur et +0.92 dans le quartile supérieur. La pente sur cinq relevés suit la même direction, tandis que la moyenne UL sur 20 relevés contribue en moyenne négativement dans le quartile supérieur. Ce contraste est compatible avec un modèle qui exploite davantage les changements récents que le niveau moyen seul. En régression, l’écart-type UL sur 20 relevés contribue en moyenne -1435 unités source dans le quartile inférieur et +863 dans le quartile supérieur. Cette association est conditionnelle aux données et aux arbres.

## 3. Cas de classification

Le VP et le FP ont le plus haut score de leur catégorie. Le VN et le FN ont le plus bas score. En cas d’égalité, le premier rang est retenu. L’avance maximale prend la première alerte utile dont l’avance mesurée est la plus grande (5.000 s), puis le plus petit rang. Pour un épisode entièrement manqué, on examine la meilleure tentative parmi les fenêtres qui pouvaient l’anticiper. Les deux débuts manqués ont pour rangs **977, 1076**.

| cas | rang_origine | prb_ul_actuels | prediction | alerte_predite | retro_cible_reelle | retro_delai_anticipation_s |
| --- | --- | --- | --- | --- | --- | --- |
| VP | 998 | 6971 | 0.9894 | True | 1 | 1.0003 |
| VN | 1081 | 3467 | 0.0127 | False | 0 | — |
| FP | 1006 | 6400 | 0.9626 | True | 0 | — |
| FN | 975 | 6251 | 0.1131 | False | 1 | — |
| Avance maximale | 1022 | 5080 | 0.82 | True | 1 | 5.0 |
| Épisode manqué | 1075 | 7773 | 0.3707 | False | 1 | — |

Les deux contributions dominantes par cas sont signées par rapport à la base du modèle, sur l’échelle log-odds.

- **VP, rang 998** · Débit UL actuel (+1.153) et Moyenne PRB UL sur 10 (+0.778).
- **VN, rang 1081** · Débit UL actuel (-1.675) et Pente PRB UL sur 5 (-1.082).
- **FP, rang 1006** · PRB UL retard 20 (+1.146) et Moyenne PRB UL sur 10 (+0.721).
- **FN, rang 975** · Écart-type PRB UL sur 20 (-1.417) et Moyenne PRB UL sur 20 (-1.018).
- **Avance maximale, rang 1022** · Moyenne PRB UL sur 20 (+0.610) et Débit UL actuel (+0.438).
- **Épisode manqué, rang 1075** · Moyenne PRB UL sur 20 (-1.748) et Écart-type PRB UL sur 20 (-1.080).

Une forte contribution positive dans un FP traduit un motif reconnu par le modèle auquel le haut relevé attendu ne succède pas. Un FN peut correspondre à une origine mal classée d’un épisode anticipé depuis une autre origine. Les résultats d’épisodes reprennent l’attribution et la déduplication de phase 04.

## 4. Cas de régression

Les deux prévisions proches minimisent l’erreur absolue sur le test. Les cinq pics suivent exactement le classement des résidus négatifs de la phase 04 parmi les cibles au seuil radio ou au-dessus.

| cas | rang_origine | prb_ul_actuels | prediction | retro_prb_ul_t_plus_5 | retro_residu |
| --- | --- | --- | --- | --- | --- |
| Estimation proche 1 | 988 | 4968 | 6666.7974 | 6666 | 0.7974 |
| Estimation proche 2 | 1029 | 6249 | 8751.3594 | 8758 | -6.6406 |
| Pic sous-estimé 1 | 1117 | 3856 | 8109.6895 | 14015 | -5905.3105 |
| Pic sous-estimé 2 | 1098 | 7985 | 7400.9595 | 12796 | -5395.0405 |
| Pic sous-estimé 3 | 1118 | 4486 | 6679.6313 | 12011 | -5331.3687 |
| Pic sous-estimé 4 | 1094 | 5928 | 6184.2842 | 10986 | -4801.7158 |
| Pic sous-estimé 5 | 1119 | 5273 | 6672.5654 | 11115 | -4442.4346 |

Les deux plus fortes contributions par cas, en unité source, expliquent la prévision calculée. Le résidu, calculé après l’observation, mesure l’écart à la cible. Une contribution positive reste compatible avec une sous-estimation du pic si la prévision totale reste trop basse.

- **Estimation proche 1, rang 988** · Écart-type PRB UL sur 20 (+648.298) et Pente PRB UL sur 5 (+406.671).
- **Estimation proche 2, rang 1029** · Moyenne volume DL sur 10 (+531.117) et Médiane délai RLC DL sur 10 (+528.104).
- **Pic sous-estimé 1, rang 1117** · Écart-type PRB UL sur 20 (+821.982) et Moyenne volume DL sur 10 (+624.835).
- **Pic sous-estimé 2, rang 1098** · Écart-type PRB UL sur 20 (-688.729) et Moyenne volume DL sur 10 (+542.319).
- **Pic sous-estimé 3, rang 1118** · Écart-type PRB UL sur 20 (+771.824) et Moyenne PRB UL sur 20 (+391.556).
- **Pic sous-estimé 4, rang 1094** · Écart-type PRB UL sur 20 (-606.872) et Moyenne volume DL sur 10 (+522.167).
- **Pic sous-estimé 5, rang 1119** · Écart-type PRB UL sur 20 (+780.054) et Moyenne PRB UL sur 20 (+375.858).

## 5. Sensibilité exploratoire sur la validation

Les familles UL et DL sont décalées, une à la fois, de ±20, ±40 et ±60 rangs sur le bloc de validation admissible. Les décalages circulaires conservent les séquences et les liens internes à la famille sauf au raccord. En classification, seules les paires sous le seuil aux deux origines entrent dans chaque comparaison. Le score perturbé et le score de référence utilisent ces mêmes paires. La dégradation est une perte d’Average Precision ou une hausse de MAE. Les étendues renseignent sur la sensibilité au décalage. La rupture entre familles peut former des configurations peu plausibles. Ces résultats restent exploratoires sur une trace courte.

| tache | groupe | median | min | max |
| --- | --- | --- | --- | --- |
| classification | DL | 0.0225 | 0.0158 | 0.0358 |
| classification | UL | 0.4385 | 0.3612 | 0.4893 |
| regression | DL | 470.5546 | 397.4735 | 533.2123 |
| regression | UL | 1541.4918 | 1368.8804 | 2149.3135 |

## 6. Portée et réutilisation

Les contributions expliquent les sorties de ces modèles sur cette trace de 19 minutes pour un seul UE. Les variables temporelles sont dépendantes et plusieurs KPI corrélés. SHAP décrit l’utilisation des entrées par le modèle. Une association ou une attribution ne démontre pas de causalité réseau. La forte utilisation relative ne démontre pas une congestion et les données ne permettent pas de valider l’efficacité d’une action corrective.

Le Live Replay peut passer à **LockedExplainer.explain** les 23 variables calculées à partir des 21 relevés déjà disponibles, instant de décision inclus. Afficher le score, sa décision et les cinq contributions dominantes avec leur échelle. Masquer les champs d’évaluation et l’étiquette descriptive du cas jusqu’à leur disponibilité. Pour le futur moteur de décision, traiter les contributions comme une aide à l’inspection RRM et QoS. Évaluer toute recommandation dans un protocole d’intervention distinct.

## 7. Figures

- Classifieur · Importance globale des variables · [PNG](../../figures/explainability/classification/01_importance.png) · [SVG](../../figures/explainability/classification/01_importance.svg)
- Régresseur · Importance globale des variables · [PNG](../../figures/explainability/regression/01_importance.png) · [SVG](../../figures/explainability/regression/01_importance.svg)
- Distribution signée des contributions du classifieur · [PNG](../../figures/explainability/classification/02_distribution.png) · [SVG](../../figures/explainability/classification/02_distribution.svg)
- Décisions correctes · contributions qui augmentent ou réduisent le score · [PNG](../../figures/explainability/classification/03_decisions.png) · [SVG](../../figures/explainability/classification/03_decisions.svg)
- Erreurs par origine et cas événementiels contrastés · [PNG](../../figures/explainability/classification/04_erreurs.png) · [SVG](../../figures/explainability/classification/04_erreurs.svg)
- Prévisions précises et fortes sous-estimations lors des pics · [PNG](../../figures/explainability/regression/02_cas_regression.png) · [SVG](../../figures/explainability/regression/02_cas_regression.svg)
- Rangs d’importance sur le test pour les deux objectifs · [PNG](../../figures/explainability/summary/01_comparaison.png) · [SVG](../../figures/explainability/summary/01_comparaison.svg)
