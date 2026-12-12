# AI-WiNet — Compte rendu de la phase 02

## 1. Périmètre et séparation

Les 1138 relevés proviennent du CSV nettoyé de la phase 01, pour un UE. Les frontières sont calculées par troncature à 70 % et 85 %. Le pas médian global est de 1.000000 s, avec des écarts de 0.999310 à 1.000800 s. Les CSV exportés suivent la configuration principale et leur effectif tient compte de l’historique, de la purge et de l’éligibilité.

| bloc | effectif_brut | effectif_exporte | debut_utc | fin_utc |
| --- | --- | --- | --- | --- |
| train | 796 | 610 | 2025-03-21T09:29:57.862580+00:00 | 2025-03-21T09:43:12.861400+00:00 |
| validation | 171 | 125 | 2025-03-21T09:43:13.861740+00:00 | 2025-03-21T09:46:03.861300+00:00 |
| test | 171 | 123 | 2025-03-21T09:46:04.861390+00:00 | 2025-03-21T09:48:54.861330+00:00 |

Pour un horizon h, chaque bloc perd ses h dernières origines. Le recul commun est de 20 relevés. L’historique de validation ou de test peut remonter avant la frontière car ces observations sont disponibles à l’origine. Les classes et performances du test sont réservées à l’évaluation finale.

## 2. Variables et prévention des fuites

Le dictionnaire documente 170 variables, dont 6 constantes et 0 avec plus de 5 % de valeurs manquantes sur l’entraînement. Les variables mobiles incluent le relevé courant en supposant sa disponibilité à la décision. L’historique maximal du compact est de 9 relevés. L’ensemble enrichi étend la mémoire à 20 relevés pour une comparaison future.

- Compact (9 entrées) · prb_ul, prb_ul_lag_5, prb_ul_mean_5, prb_ul_delta_1, prb_ul_std_10, throughput_ul, prb_dl, delay_dl, throughput_dl
- Enrichi (23 entrées) · prb_ul, prb_ul_lag_5, prb_ul_mean_5, prb_ul_delta_1, prb_ul_std_10, throughput_ul, prb_dl, delay_dl, throughput_dl, prb_ul_lag_1, prb_ul_lag_3, prb_ul_lag_10, prb_ul_lag_20, prb_ul_mean_10, prb_ul_mean_20, prb_ul_std_20, prb_ul_max_10, prb_ul_slope_5, throughput_ul_std_10, throughput_dl_mean_10, delay_dl_median_10, prb_dl_mean_10, volume_dl_mean_10

La corrélation Pearson volume UL–débit UL atteint 0.999967 sur l’entraînement. Le filtre à |Pearson| ≥ 0,98 réduit les doublons d’information selon l’ordre de priorité explicité. Les ratios débit/PRB restent diagnostiques faute d’unités physiques confirmées. Les horodatages et rangs des CSV servent à l’audit. Les tests automatisés vérifient la causalité par troncature et perturbation du futur, les seuils, la purge et l’alignement des cibles.

## 3. Cibles et disponibilité d’épisodes

A classe le relevé exact à t+h. B classe la présence d’un haut relevé entre t+1 et t+h. Le seuil repose sur le quantile d’entraînement. À charge basse, B correspond au début d’un épisode dans l’horizon. À charge haute, B peut décrire la continuation immédiate ou un retour après interruption. Les résultats de ces groupes figurent dans `target_analysis.csv`.

| bloc | quantile | seuil | part_positive | episodes_bloc | onsets_eligibles_pour_B |
| --- | --- | --- | --- | --- | --- |
| train | 0.75 | 7504.25 | 0.5979 | 91 | 90 |
| validation | 0.75 | 7504.25 | 0.6265 | 18 | 18 |
| train | 0.8 | 8005.0 | 0.5422 | 82 | 82 |
| validation | 0.8 | 8005.0 | 0.5602 | 17 | 17 |
| train | 0.9 | 9218.5 | 0.2685 | 37 | 37 |
| validation | 0.9 | 9218.5 | 0.3012 | 7 | 7 |

Les épisodes sont les suites de hauts relevés contigus. Un début peut entrer dans le dénominateur événementiel si une origine à charge basse et admissible peut lui être attribuée. Chaque alerte est associée au premier début dans sa fenêtre. Plusieurs alertes pour le même début sont dédupliquées et l’avance maximale observée correspond à la première alerte. Les épisodes aux bords peuvent avoir un début censuré ou une fenêtre d’anticipation non admissible.

## 4. Références et décision

La tendance utilise la pente nette des quatre derniers intervalles, amortie de moitié. Les résultats suivants montrent l’effet du changement de formulation et d’horizon pour cette règle, sur toutes les origines de validation au Q80.

| formulation | horizon_releves | balanced_accuracy | precision | recall | f1 |
| --- | --- | --- | --- | --- | --- |
| A | 5 | 0.641 | 0.438 | 0.5 | 0.467 |
| B | 5 | 0.693 | 0.852 | 0.495 | 0.626 |
| A | 10 | 0.506 | 0.254 | 0.375 | 0.303 |
| B | 10 | 0.665 | 0.879 | 0.504 | 0.641 |
| A | 30 | 0.53 | 0.286 | 0.541 | 0.374 |
| B | 30 | — | 1.0 | 0.56 | 0.718 |

Au Q80 et à 30 relevés, B donne uniquement des positifs en validation sur l’ensemble des origines admissibles. L’exactitude équilibrée est alors indéfinie car la spécificité ne peut pas être estimée. La proportion de positifs augmente mécaniquement lorsque la fenêtre future s’allonge pour une même origine. Le nombre d’origines admissibles varie aussi avec la purge.

**Configuration principale d’exploration** · B, horizon de cinq relevés, Q80 d’entraînement à **8005.0** en unité source, avec décision sous le seuil. La validation couvre des horizons réels de 4.999560 à 5.000480 s. Ce choix donne une alerte actionnable, limite le chevauchement des fenêtres et préserve davantage d’événements que le Q90. Il repose sur ces critères opérationnels. Le tableau complet documente les performances sans sélectionner le meilleur score observé.

L’entraînement exporté comprend **288 positifs sur 610** (47.2%) et la validation **58 sur 125** (46.4%). Sur toutes les origines positives de B en validation, 58 démarrent sous le seuil, 25 prolongent immédiatement la charge et 10 annoncent un retour après interruption.

| bloc | methode | accuracy | balanced_accuracy | precision | recall | f1 | tn | fp | fn | tp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| train | Majorité | 0.528 | 0.5 | 0.0 | 0.0 | 0.0 | 322 | 0 | 288 | 0 |
| train | Persistance | 0.528 | 0.5 | 0.0 | 0.0 | 0.0 | 322 | 0 | 288 | 0 |
| train | Tendance | 0.595 | 0.572 | 0.873 | 0.167 | 0.28 | 315 | 7 | 240 | 48 |
| validation | Majorité | 0.536 | 0.5 | 0.0 | 0.0 | 0.0 | 67 | 0 | 58 | 0 |
| validation | Persistance | 0.536 | 0.5 | 0.0 | 0.0 | 0.0 | 67 | 0 | 58 | 0 |
| validation | Tendance | 0.616 | 0.589 | 0.857 | 0.207 | 0.333 | 65 | 2 | 46 | 12 |

| bloc | methode | episodes_eligibles | episodes_anticipes | episodes_manques | delai_median_s | fausses_alertes_a_charge_basse |
| --- | --- | --- | --- | --- | --- | --- |
| train | Majorité | 82.0 | 0.0 | 82.0 | — | 0.0 |
| train | Persistance | 82.0 | 0.0 | 82.0 | — | 0.0 |
| train | Tendance | 82.0 | 35.0 | 47.0 | 3.0 | 7.0 |
| validation | Majorité | 17.0 | 0.0 | 17.0 | — | 0.0 |
| validation | Persistance | 17.0 | 0.0 | 17.0 | — | 0.0 |
| validation | Tendance | 17.0 | 8.0 | 9.0 | 3.5 | 2.0 |

La persistance est mécaniquement négative lorsque la décision est prise sous le seuil. La majorité est également négative ici, car les positifs sont minoritaires dans la population d’entraînement à charge basse. La tendance obtient un F1 de **0.333** et une exactitude équilibrée de **0.589** en validation à charge basse. Les 82 débuts éligibles en entraînement et les 17 en validation sont les unités les plus proches d’événements distincts. Les origines qui partagent une même fenêtre future sont dépendantes. La trace d’environ 19 min, l’UE unique et l’absence d’étiquettes de congestion empêchent de conclure à une classification robuste ou généralisable.

## 5. Suite scientifique

En phase 03, comparer la classification exploratoire aux références sur les mêmes origines et purger chaque frontière interne lors de la validation chronologique. Rapporter conjointement les erreurs par origine, le rappel par épisode et le délai d’avance. Une régression des PRB UL futurs à t+5, évaluée contre la persistance avec MAE et erreurs pendant les pics, exploiterait aussi les variations sous le seuil. Pour établir la robustesse, il faudrait des traces indépendantes couvrant plusieurs UE et profils de trafic, avec des mesures permettant de relier charge et QoS. Le bloc de test doit être utilisé une fois, après verrouillage des choix.

## 6. Figures

- Découpage chronologique de la trace KPM · [PNG](../../figures/feature_engineering/01_decoupage.png) · [SVG](../../figures/feature_engineering/01_decoupage.svg)
- Seuils d’entraînement appliqués aux séries de développement · [PNG](../../figures/feature_engineering/02_seuils.png) · [SVG](../../figures/feature_engineering/02_seuils.svg)
- Historique disponible à une origine réelle · [PNG](../../figures/feature_engineering/03_historique.png) · [SVG](../../figures/feature_engineering/03_historique.svg)
- Équilibre des classes par horizon et seuil · [PNG](../../figures/feature_engineering/04_classes.png) · [SVG](../../figures/feature_engineering/04_classes.svg)
- Épisodes de forte utilisation relative en validation · [PNG](../../figures/feature_engineering/05_episodes.png) · [SVG](../../figures/feature_engineering/05_episodes.svg)
- Origines positives (couleur) et négatives (gris) en validation · [PNG](../../figures/feature_engineering/06_formulations.png) · [SVG](../../figures/feature_engineering/06_formulations.svg)
- Références en validation · Q80, horizon de 5 relevés · [PNG](../../figures/feature_engineering/07_baselines.png) · [SVG](../../figures/feature_engineering/07_baselines.svg)
- Erreurs d’alerte depuis une charge basse en validation · [PNG](../../figures/feature_engineering/08_erreurs.png) · [SVG](../../figures/feature_engineering/08_erreurs.svg)
- Redondance des candidats compacts sur l’entraînement · [PNG](../../figures/feature_engineering/09_redondance.png) · [SVG](../../figures/feature_engineering/09_redondance.svg)
- Début d’épisode anticipé par la référence de tendance · [PNG](../../figures/feature_engineering/10_anticipation.png) · [SVG](../../figures/feature_engineering/10_anticipation.svg)
