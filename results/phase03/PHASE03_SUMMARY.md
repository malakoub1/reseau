# AI-WiNet — Compte rendu de la phase 03

## 1. Protocole et intégrité des données

La classification estime le risque d’un premier haut relevé dans les cinq prochains pas, lorsque la charge courante est sous **8,005** en unité source. La régression prévoit le niveau ponctuel des PRB UL à t+5 sur toutes les origines admissibles. L’entraînement utilise 610 et 771 origines, respectivement. La validation externe en utilise 125 et 166. Le test, dont le premier rang est 967, est réservé à la prochaine phase. La lecture du CSV KPM se termine au rang 966.

Les 9 variables compactes reconstruites et les cibles binaires sont exactement égales aux exports de phase 02. Les ensembles de 9 et 23 entrées sont comparés sur les mêmes origines au sein de chaque expérience. Les variables incluent seulement des données disponibles à l’origine. Les schémas et le seuil radio de phase 02 ont été fixés à partir du bloc d’entraînement complet. Les folds sélectionnent les configurations conditionnellement à ces choix. Ils ne constituent donc pas une estimation indépendante de l’ensemble du processus de préparation.

Les trois folds croissants purgent les cinq derniers rangs du préfixe d’entraînement et les cinq derniers rangs de la validation interne. Les cibles d’ajustement se terminent strictement avant chaque frontière. Les scalers sont ajustés dans les folds et sur l’entraînement seul pour les modèles finaux. Aucun rééchantillonnage n’a été appliqué.

| experience | fold | frontiere_rang | fin_exclusive_rang | n_train | n_val | positifs_train | positifs_val |
| --- | --- | --- | --- | --- | --- | --- | --- |
| classification | 1 | 318 | 477 | 235 | 112 | 115.0 | 59.0 |
| classification | 2 | 477 | 636 | 351 | 135 | 178.0 | 58.0 |
| classification | 3 | 636 | 796 | 491 | 115 | 237.0 | 48.0 |
| regression | 1 | 318 | 477 | 293 | 154 | — | — |
| regression | 2 | 477 | 636 | 452 | 154 | — | — |
| regression | 3 | 636 | 796 | 611 | 155 | — | — |

## 2. Sélection interne

Les recherches comparent 24 configurations de classification et 18 de régression, chacune sur trois folds. Le score est l’exactitude équilibrée au seuil 0,5 en classification et la MAE en régression. Les seuils internes parcourent 0,20 à 0,80 par pas de 0,05 sur les prédictions hors échantillon, avec priorité à l’exactitude équilibrée puis à la diminution des faux positifs. Les probabilités n’ont pas été recalibrées.

| expérience | famille | ensemble | moyenne | écart-type | seuil |
| --- | --- | --- | --- | --- | --- |
| classification | Logistique | enrichi | 0.833 | 0.026 | 0.6 |
| classification | Forêt aléatoire | enrichi | 0.832 | 0.025 | 0.5 |
| classification | XGBoost | enrichi | 0.838 | 0.023 | 0.4 |
| regression | Ridge | enrichi | 1266.401 | 172.85 | — |
| regression | Forêt aléatoire | enrichi | 1176.936 | 261.884 | — |
| regression | XGBoost | enrichi | 1009.854 | 148.883 | — |

## 3. Classification en validation externe

| modele | ensemble | seuil_decision | accuracy | balanced_accuracy | precision | recall | specificity | f1 | roc_auc | average_precision | brier_score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Majorité | — | — | 0.536 | 0.5 | 0.0 | 0.0 | 1.0 | 0.0 | — | — | — |
| Persistance | — | — | 0.536 | 0.5 | 0.0 | 0.0 | 1.0 | 0.0 | — | — | — |
| Tendance | — | — | 0.616 | 0.589 | 0.857 | 0.207 | 0.97 | 0.333 | — | — | — |
| Toujours positive | — | — | 0.464 | 0.5 | 0.464 | 1.0 | 0.0 | 0.634 | — | — | — |
| Logistique · 0,50 | enrichi | 0.5 | 0.784 | 0.783 | 0.763 | 0.776 | 0.791 | 0.769 | 0.886 | 0.884 | 0.137 |
| Logistique · seuil interne | enrichi | 0.6 | 0.792 | 0.784 | 0.848 | 0.672 | 0.896 | 0.75 | 0.886 | 0.884 | 0.137 |
| Forêt aléatoire · 0,50 | enrichi | 0.5 | 0.848 | 0.848 | 0.831 | 0.845 | 0.851 | 0.838 | 0.936 | 0.937 | 0.104 |
| Forêt aléatoire · seuil interne | enrichi | 0.5 | 0.848 | 0.848 | 0.831 | 0.845 | 0.851 | 0.838 | 0.936 | 0.937 | 0.104 |
| XGBoost · 0,50 | enrichi | 0.5 | 0.872 | 0.871 | 0.862 | 0.862 | 0.881 | 0.862 | 0.942 | 0.934 | 0.095 |
| XGBoost · seuil interne | enrichi | 0.4 | 0.872 | 0.876 | 0.818 | 0.931 | 0.821 | 0.871 | 0.942 | 0.934 | 0.095 |

| modele | tn | fp | fn | tp | temps_apprentissage_s | temps_inference_ms_par_origine |
| --- | --- | --- | --- | --- | --- | --- |
| Majorité | 67 | 0 | 58 | 0 | — | 1e-05 |
| Persistance | 67 | 0 | 58 | 0 | — | 1e-05 |
| Tendance | 65 | 2 | 46 | 12 | — | 5e-05 |
| Toujours positive | 0 | 67 | 0 | 58 | — | 1e-05 |
| Logistique · 0,50 | 53 | 14 | 13 | 45 | 0.01356 | 0.00541 |
| Logistique · seuil interne | 60 | 7 | 19 | 39 | 0.01356 | 0.00527 |
| Forêt aléatoire · 0,50 | 57 | 10 | 9 | 49 | 0.5213 | 0.06813 |
| Forêt aléatoire · seuil interne | 57 | 10 | 9 | 49 | 0.5213 | 0.06914 |
| XGBoost · 0,50 | 59 | 8 | 8 | 50 | 0.10808 | 0.01208 |
| XGBoost · seuil interne | 55 | 12 | 4 | 54 | 0.10808 | 0.01215 |

Le classifieur recommandé est **XGBoost**, ensemble **enrichi**, au seuil probabiliste **0.40**. Ses hyperparamètres essayés et retenus sont `{"colsample_bytree": 1.0, "learning_rate": 0.06, "max_depth": 3, "min_child_weight": 3, "n_estimators": 140, "reg_lambda": 3.0, "subsample": 1.0}`. Les autres réglages et les entrées ordonnées figurent dans les métadonnées. Il atteint une exactitude équilibrée de **0.876** et un F1 de **0.871**, contre **0.871** et **0.862** à 0,5 pour le même estimateur. La moyenne de ses trois folds vaut 0.838 au seuil 0,5.

La tendance récente est la référence opérationnelle. L’écart d’exactitude équilibrée du modèle recommandé par rapport à cette référence vaut **+0.287**, et l’écart de F1 vaut **+0.538**. Le F1 de la référence toujours positive montre l’intérêt de lire conjointement la spécificité et les fausses alertes. La validation externe a servi à comparer les finalistes. Ses scores restent exploratoires.

## 4. Évaluation événementielle

Chaque alerte est attribuée au premier début accessible dans sa fenêtre. Les alertes concernant le même début sont dédupliquées. La première alerte utile donne l’avance mesurée. Un incident de fausse alerte regroupe les seuls faux positifs aux rangs originaux consécutifs, donc une absence d’alerte, une alerte correcte ou un rang non admissible interrompt le regroupement.

| modele | episodes_eligibles | episodes_anticipes | episodes_manques | rappel_episode | delai_median_s | delai_min_s | delai_max_s | fausses_alertes | incidents_fausse_alerte |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Majorité | 17 | 0 | 17 | 0.0 | — | — | — | 0 | 0 |
| Persistance | 17 | 0 | 17 | 0.0 | — | — | — | 0 | 0 |
| Tendance | 17 | 8 | 9 | 0.471 | 3.5 | 1.0 | 4.0 | 2 | 2 |
| Toujours positive | 17 | 17 | 0 | 1.0 | 3.0 | 1.0 | 5.0 | 67 | 6 |
| Logistique · 0,50 | 17 | 16 | 1 | 0.941 | 3.0 | 1.0 | 5.0 | 14 | 6 |
| Logistique · seuil interne | 17 | 15 | 2 | 0.882 | 3.0 | 1.0 | 5.0 | 7 | 5 |
| Forêt aléatoire · 0,50 | 17 | 15 | 2 | 0.882 | 3.0 | 1.0 | 5.0 | 10 | 5 |
| Forêt aléatoire · seuil interne | 17 | 15 | 2 | 0.882 | 3.0 | 1.0 | 5.0 | 10 | 5 |
| XGBoost · 0,50 | 17 | 16 | 1 | 0.941 | 3.0 | 1.0 | 5.0 | 8 | 6 |
| XGBoost · seuil interne | 17 | 17 | 0 | 1.0 | 3.0 | 1.0 | 5.0 | 12 | 7 |

Le classifieur anticipe **17/17** débuts éligibles, avec une avance médiane de **3.00 s** et **7 incidents**. La tendance en anticipe **8/17**, avec **2 incidents**. Cette comparaison donne le coût en alertes du gain éventuel de rappel. L’avance observée dépend du moment où le modèle déclenche et peut être inférieure à cinq secondes.

## 5. Régression en validation externe

| modele | ensemble | mae | rmse | r2 | erreur_absolue_mediane | biais | mae_pics | biais_pics | gain_mae_vs_persistance_pct | temps_inference_ms_par_origine |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Persistance | — | 2342.6325 | 3075.4972 | -0.3404 | 1897.5 | -7.4759 | 3042.9286 | -2047.0714 | 0.0 | 0.0 |
| Moyenne mobile | — | 2515.188 | 3230.5898 | -0.479 | 2106.3 | -27.4048 | 3169.3429 | -2450.9619 | -7.3659 | 0.0 |
| Tendance | — | 2624.1875 | 3372.5318 | -0.6118 | 2197.5625 | 26.6017 | 3245.4226 | -1278.2321 | -12.0187 | 0.0 |
| Ridge | enrichi | 1364.741 | 1807.7839 | 0.5369 | 1035.9255 | -93.5993 | 2189.1881 | -1623.0971 | 41.7433 | 0.0039 |
| Forêt aléatoire | enrichi | 1143.3799 | 1550.5801 | 0.6593 | 883.4089 | -65.8141 | 1879.5165 | -1762.2825 | 51.1925 | 0.0567 |
| XGBoost | enrichi | 926.4343 | 1319.2367 | 0.7534 | 579.5352 | -171.7974 | 1525.3638 | -1325.6752 | 60.4533 | 0.0101 |

Le modèle recommandé parmi les estimateurs ajustés est **XGBoost**, ensemble **enrichi**. Les hyperparamètres retenus sont `{"colsample_bytree": 1.0, "learning_rate": 0.06, "max_depth": 3, "min_child_weight": 3, "n_estimators": 140, "reg_lambda": 3.0, "subsample": 1.0}`. Sa MAE est de **926.4** en validation et de **1009.9** en moyenne interne. Son gain relatif de MAE face à la persistance est de **+60.5 %**. La meilleure référence classique sur cette validation est **Persistance**, avec une MAE de **2342.6**. L’écart de MAE en faveur du modèle ajusté vaut **+1416.2** en unité source. Sur les 42 cibles au seuil ou au-dessus, le modèle obtient une MAE de **1525.4** et un biais de **-1325.7**. Les résultats sont alignés sur l’instant cible.

## 6. Reproductibilité, limites et phase suivante

Les deux estimateurs sauvegardés ont été ajustés exclusivement sur l’entraînement. Un second ajustement avec les mêmes paramètres et le rechargement joblib reproduisent exactement leurs prédictions. Les durées d’inférence sont des médianes de 15 appels en lots divisées par leur effectif. Elles dépendent de la machine et excluent la construction des variables et les délais de collecte.

La trace couvre environ 19 minutes et un seul UE. Les origines voisines et leurs cibles sont dépendantes. Les unités physiques de certains KPI restent à confirmer. Le seuil mesure une forte utilisation relative. Une conclusion de congestion exigerait des mesures de capacité, de files et de QoS. Les données ne permettent pas de démontrer l’efficacité d’une action corrective ni la généralisation à d’autres réseaux 5G. La faible quantité d’épisodes distingue mal les modèles proches et les hyperparamètres ont été recherchés dans un espace volontairement restreint.

Après validation scientifique, évaluer une seule fois les configurations verrouillées sur le test. Comparer les résultats à la tendance et à la meilleure référence de régression, avec la persistance comme ancrage. Rapporter les erreurs pendant les pics, les faux incidents et l’avance réellement obtenue. Toute évaluation de transfert ou d’effet d’une recommandation demandera des traces indépendantes et des mesures supplémentaires.

## 7. Figures

- Scores de classification par origine en validation · [PNG](../../figures/model_training/classification/01_scores.png) · [SVG](../../figures/model_training/classification/01_scores.svg)
- Matrices de confusion aux seuils internes · [PNG](../../figures/model_training/classification/02_confusions.png) · [SVG](../../figures/model_training/classification/02_confusions.svg)
- Discrimination probabiliste en validation · [PNG](../../figures/model_training/classification/03_probabilites.png) · [SVG](../../figures/model_training/classification/03_probabilites.svg)
- Compromis du seuil interne · XGBoost · [PNG](../../figures/model_training/classification/04_seuil.png) · [SVG](../../figures/model_training/classification/04_seuil.svg)
- Comparaison des ensembles en validation interne · [PNG](../../figures/model_training/classification/05_ensembles.png) · [SVG](../../figures/model_training/classification/05_ensembles.svg)
- Détection des épisodes et fausses alertes regroupées · [PNG](../../figures/model_training/classification/06_evenements.png) · [SVG](../../figures/model_training/classification/06_evenements.svg)
- Alertes et délais en validation · XGBoost · [PNG](../../figures/model_training/classification/07_chronologie.png) · [SVG](../../figures/model_training/classification/07_chronologie.svg)
- Prévisions ponctuelles à cinq relevés en validation · [PNG](../../figures/model_training/regression/01_series.png) · [SVG](../../figures/model_training/regression/01_series.svg)
- Erreurs de régression globales et pendant les pics · [PNG](../../figures/model_training/regression/02_erreurs.png) · [SVG](../../figures/model_training/regression/02_erreurs.svg)
- Prévisions et résidus alignés sur la cible · XGBoost · [PNG](../../figures/model_training/regression/03_residus.png) · [SVG](../../figures/model_training/regression/03_residus.svg)
