# AI-WiNet — Évaluation finale sur le test réservé

## 1. Protocole verrouillé

Les deux XGBoost sauvegardés ont été rechargés et utilisés sans ajustement. Ils utilisent les mêmes 23 variables enrichies, 140 arbres, une profondeur de 3, un taux d’apprentissage de 0,06, min_child_weight de 3, reg_lambda de 3, subsample et colsample_bytree à 1 et la graine 42. Les versions et les empreintes complètes figurent dans le manifeste. Le classifieur utilise un seuil de décision de **0.40** et un seuil radio de **8005** en unité source. Le seuil 0,50 est une comparaison secondaire fixée à l’avance. Les scores probabilistes XGBoost n’ont pas été recalibrés.

Le test contient les rangs 967 à 1137, du 2025-03-21T09:46:04.861390+00:00 au 2025-03-21T09:48:54.861330+00:00. Les cinq dernières origines sont purgées. Les 123 origines classées sont sous le seuil à t. La régression inclut 166 origines. Les rangs, cibles, horodatages et entrées compactes reconstruits correspondent au fichier test de phase 02. Les variables causales peuvent utiliser les relevés antérieurs à la frontière en tant qu’historique déjà disponible. Les cibles restent à l’intérieur du test. Les empreintes des modèles restent identiques avant et après l’évaluation.

## 2. Classification et événements

| modele | accuracy | balanced_accuracy | precision | recall | specificity | f1 | roc_auc | average_precision | brier_score | tn | fp | fn | tp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Majorité | 0.407 | 0.5 | 0.0 | 0.0 | 1.0 | 0.0 | — | — | — | 50 | 0 | 73 | 0 |
| Persistance | 0.407 | 0.5 | 0.0 | 0.0 | 1.0 | 0.0 | — | — | — | 50 | 0 | 73 | 0 |
| Toujours positive | 0.593 | 0.5 | 0.593 | 1.0 | 0.0 | 0.745 | — | — | — | 0 | 50 | 0 | 73 |
| Tendance | 0.496 | 0.575 | 1.0 | 0.151 | 1.0 | 0.262 | — | — | — | 50 | 0 | 62 | 11 |
| XGBoost · 0,40 | 0.837 | 0.841 | 0.896 | 0.822 | 0.86 | 0.857 | 0.937 | 0.936 | 0.113 | 43 | 7 | 13 | 60 |
| XGBoost · 0,50 | 0.837 | 0.85 | 0.934 | 0.781 | 0.92 | 0.851 | 0.937 | 0.936 | 0.113 | 46 | 4 | 16 | 57 |

| modele | episodes_eligibles | episodes_anticipes | episodes_manques | rappel_episode | delai_median_s | delai_moyen_s | delai_min_s | delai_max_s | fausses_alertes | incidents_fausse_alerte |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Majorité | 23 | 0 | 23 | 0.0 | — | — | — | — | 0 | 0 |
| Persistance | 23 | 0 | 23 | 0.0 | — | — | — | — | 0 | 0 |
| Toujours positive | 23 | 23 | 0 | 1.0 | 3.0 | 3.174 | 2.0 | 5.001 | 50 | 6 |
| Tendance | 23 | 8 | 15 | 0.348 | 1.5 | 1.875 | 1.0 | 4.0 | 0 | 0 |
| XGBoost · 0,40 | 23 | 21 | 2 | 0.913 | 3.0 | 2.952 | 2.0 | 5.0 | 7 | 5 |
| XGBoost · 0,50 | 23 | 21 | 2 | 0.913 | 3.0 | 2.857 | 2.0 | 5.0 | 4 | 3 |

Au seuil verrouillé, XGBoost anticipe **21/23** débuts, contre **8/23** pour la tendance récente. Le gain est de **+13** débuts et **+0.595** en F1. Cela s’accompagne de **7 contre 0** faux positifs et **5 contre 0** incidents de fausse alerte. L’avance effective est de **3.00 s de médiane, 2.95 s de moyenne et une plage de 2.00 à 5.00 s**. L’horizon indique la fenêtre examinée et l’avance observée dépend de l’instant de la première alerte utile.

Les alertes sont attribuées au premier début accessible, puis dédupliquées. Les fautes contiguës en rang brut sont regroupées en incidents. Les faux négatifs dénombrent des origines, dont certaines peuvent concerner un épisode identifié depuis une autre origine. Les cas suivants sont les faux négatifs aux scores les plus faibles.

| rang_origine | prb_ul_actuels | score_xgboost | retro_episode_id | retro_debut_episode_utc |
| --- | --- | --- | --- | --- |
| 975 | 6251 | 0.11309999972581863 | 977 | 2025-03-21 09:46:14.861410+00:00 |
| 1074 | 7399 | 0.1200999990105629 | 1076 | 2025-03-21 09:47:53.861230+00:00 |
| 1116 | 3667 | 0.14949999749660492 | 1121 | 2025-03-21 09:48:38.861580+00:00 |
| 1053 | 4670 | 0.1678999960422516 | 1057 | 2025-03-21 09:47:34.861830+00:00 |
| 987 | 3551 | 0.21660000085830688 | 992 | 2025-03-21 09:46:29.861400+00:00 |

## 3. Régression ponctuelle à t+5

| modele | mae | rmse | r2 | erreur_absolue_mediane | biais | mae_pics | biais_pics | gain_mae_vs_persistance_pct | temps_inference_ms_par_origine |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Persistance | 2314.33735 | 2892.59536 | -0.26085 | 1950.5 | -129.62651 | 3174.33333 | -2320.58333 | 0.0 | 0.0 |
| Moyenne mobile | 2325.9 | 2973.44496 | -0.33232 | 1948.1 | -175.7241 | 2931.94167 | -2590.39167 | -0.49961 | 0.0 |
| Tendance | 2500.38027 | 3164.15979 | -0.50871 | 2315.0625 | -66.04593 | 3186.95833 | -1643.68229 | -8.03871 | 2e-05 |
| XGBoost | 1019.71509 | 1536.82983 | 0.64409 | 584.99805 | -216.43353 | 1636.9624 | -1406.62985 | 55.93922 | 0.0092 |

La MAE XGBoost atteint **1019.7**, contre **2314.3** pour la persistance, soit un gain relatif de **+55.9 %**. Pendant les 48 pics, sa MAE est de **1637.0** et son biais de **-1406.6**. Le tableau ci-dessous identifie les sous-estimations les plus fortes parmi les cibles au seuil ou au-dessus. Le résidu est la prévision moins l’observation.

| rang_cible | retro_timestamp_cible | prb_ul_actuels | retro_prb_ul_t_plus_5 | prevision_xgboost | retro_residu |
| --- | --- | --- | --- | --- | --- |
| 1122 | 2025-03-21 09:48:39.861250+00:00 | 3856 | 14015 | 8109.7001953125 | -5905.3 |
| 1103 | 2025-03-21 09:48:20.861460+00:00 | 7985 | 12796 | 7401.0 | -5395.0 |
| 1123 | 2025-03-21 09:48:40.861290+00:00 | 4486 | 12011 | 6679.60009765625 | -5331.4 |
| 1099 | 2025-03-21 09:48:16.861420+00:00 | 5928 | 10986 | 6184.2998046875 | -4801.7 |
| 1124 | 2025-03-21 09:48:41.861240+00:00 | 5273 | 11115 | 6672.60009765625 | -4442.4 |

Les temps d’inférence détaillés par méthode figurent dans les CSV. Ils sont mesurés après échauffement sur des lots de test et ramenés à une origine, sans inclure l’acquisition ni le calcul des variables.

## 4. Stabilité entre validation et test

| domaine | metrique | validation | test | ecart_test_moins_validation |
| --- | --- | --- | --- | --- |
| classification | balanced_accuracy | 0.876 | 0.841 | -0.035 |
| classification | f1 | 0.871 | 0.857 | -0.014 |
| classification | fp | 12.0 | 7.0 | -5.0 |
| episodes | rappel_episode | 1.0 | 0.913 | -0.087 |
| episodes | incidents_fausse_alerte | 7.0 | 5.0 | -2.0 |
| regression | mae | 926.434 | 1019.715 | 93.281 |
| regression | rmse | 1319.237 | 1536.83 | 217.593 |
| regression | biais_pics | -1325.675 | -1406.63 | -80.955 |

La part positive passe de **46.4%** à **59.3%**. Voici les médianes des KPI sur les deux blocs bruts. Les écarts interquartiles figurent dans le CSV comparatif.

| indicateur | validation | test |
| --- | --- | --- |
| prb_dl | 126.0 | 130.0 |
| prb_ul | 6304.0 | 6387.0 |
| volume_dl | 7.0 | 7.0 |
| volume_ul | 1107.0 | 1191.0 |
| delay_dl | 8.81 | 8.92 |
| throughput_dl | 0.0 | 0.0 |
| throughput_ul | 1130.34 | 1204.23 |

Des variations de charge et de structure temporelle entre les deux blocs peuvent contribuer aux écarts de scores. Les statistiques de bloc servent à décrire ces différences. Les fenêtres partagent des observations et le nombre de débuts distincts est limité. Les résultats sont descriptifs et aucun intervalle de confiance n’est avancé.

## 5. Portée réseau et suite

Sur ce bloc de la trace, la classification et la régression peuvent alimenter une supervision RRM à court terme, par exemple pour signaler une hausse relative de la demande radio ou afficher une prévision ponctuelle accompagnée de son erreur historique. En contexte QoS, les alertes peuvent orienter l’inspection simultanée du débit et du délai. Les fortes sous-estimations pendant les pics et les faux incidents comptent dans cette lecture opérationnelle.

La trace couvre environ 19 minutes et un seul UE. Des unités physiques et la provenance de l’horloge restent à confirmer. Une forte utilisation relative ne prouve ni congestion ni saturation. Les mesures disponibles ne démontrent aucune réduction de latence, amélioration de débit, optimisation effective de l’allocation ou efficacité d’une intervention. La généralisation à d’autres réseaux 5G demanderait des traces indépendantes.

Pour Explainable AI, examiner les erreurs et les cas correctement anticipés à configuration figée, en tenant compte de la corrélation des variables retardées et des KPI. Pour le futur moteur de décision, considérer les alertes comme une aide à la vérification, journaliser les faux incidents et valider toute action dans un protocole réseau séparé. En Live Replay, afficher les entrées et prévisions à l’origine, puis dévoiler les champs rétrospectifs seulement à l’instant indiqué par le schéma JSON.

## 6. Figures

- Classification sur le bloc de test · [PNG](../../figures/final_evaluation/classification/01_scores.png) · [SVG](../../figures/final_evaluation/classification/01_scores.svg)
- Matrices de confusion des deux approches principales · [PNG](../../figures/final_evaluation/classification/02_confusion.png) · [SVG](../../figures/final_evaluation/classification/02_confusion.svg)
- Discrimination des scores XGBoost sur le test · [PNG](../../figures/final_evaluation/classification/03_discrimination.png) · [SVG](../../figures/final_evaluation/classification/03_discrimination.svg)
- Comparaison des modèles verrouillés entre validation et test · [PNG](../../figures/final_evaluation/summary/01_validation_test.png) · [SVG](../../figures/final_evaluation/summary/01_validation_test.svg)
- Bilan événementiel par méthode sur le test · [PNG](../../figures/final_evaluation/classification/04_evenements.png) · [SVG](../../figures/final_evaluation/classification/04_evenements.svg)
- Alertes à leur origine et épisodes observés sur le test · [PNG](../../figures/final_evaluation/classification/05_chronologie.png) · [SVG](../../figures/final_evaluation/classification/05_chronologie.svg)
- Prévisions ponctuelles alignées sur l’instant cible t+5 · [PNG](../../figures/final_evaluation/regression/01_series.png) · [SVG](../../figures/final_evaluation/regression/01_series.svg)
- Erreurs de prévision globales et pendant les hauts relevés · [PNG](../../figures/final_evaluation/regression/02_erreurs.png) · [SVG](../../figures/final_evaluation/regression/02_erreurs.svg)
- Analyse des résidus et des sous-estimations aux pics · [PNG](../../figures/final_evaluation/regression/03_residus.png) · [SVG](../../figures/final_evaluation/regression/03_residus.svg)
- Compromis d’alerte et dispersion des erreurs aux pics · [PNG](../../figures/final_evaluation/summary/02_synthese.png) · [SVG](../../figures/final_evaluation/summary/02_synthese.svg)
