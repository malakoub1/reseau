# AI-WiNet — Compte rendu de la phase 01

## 1. Périmètre expérimental

Le classeur local `OAI_KPM.xlsx.xlsx` présente la structure suivante.

| Feuille | Lignes | Colonnes | Graphiques |
| --- | --- | --- | --- |
| KPM Metrics | 1138 | 11 | 0 |
| iperf3 traffic | 840 | 5 | 0 |
| KPM vs iperf3 | 0 | 0 | 2 |

Le dépôt OAI-KPM documente un environnement expérimental 5G émulé et un trafic montant injecté via iPerf3. Le résumé public évoque cinq semaines et environ 10 080 échantillons. Le contenu KPM analysé ici s’étend de **2025-03-21T09:29:57.862580+00:00** à **2025-03-21T09:48:54.861330+00:00**, soit **1136.998750 s**. [Dépôt OAI-KPM](https://github.com/CTTCADAPTRU/OAI-KPM-dataset)

iPerf3 couvre 0 à 50340 s avec un pas médian de 60 s, en 5 itérations. Le débit mesuré moyen atteint 1490.69 kbps. L’écart moyen mesure moins consigne vaut +4.38 kbps. Un alignement avec les KPM exigerait une origine temporelle commune vérifiée. La feuille de comparaison contient deux graphiques Excel.

## 2. Qualité et préparation

Le KPM compte 1138 observations brutes et 11 colonnes. Dix champs documentés sont complets, finis et dépourvus de valeurs négatives. On dénombre 0 doublon intégral et 1 UE distinct. Le champ annexe `Unnamed: 10` (50 400 sur une ligne) est écarté faute de définition. Aucun relevé n’est écarté et aucune valeur n’est imputée. Les dix champs documentés sont renommés et préservés, avec conversion temporelle de `Latency`.

Les valeurs brutes de `Latency` s’étendent de 1742549397862580 à 1742550534861330 et leurs écarts s’étendent de 999310 à 1000800. L’échelle Unix en microsecondes explique conjointement l’ordre de grandeur et les écarts, en dépit du libellé de latence dans le README. La conversion UTC reste une interprétation de l’encodage. Après tri, le pas médian vaut 1.000000 s, avec une plage [0.999310, 1.000800] s et un écart-type de 0.000174 s. Aucun écart ne dépasse 1,5 s. `elapsed_seconds` est relatif au premier relevé. Le délai descendant est représenté par `DRB.RlcSduDelayDl`.

Les bornes de Tukey servent au repérage descriptif. Les points hors bornes sont conservés pour étudier d’éventuels régimes radio rares.

| Indicateur | borne_basse | borne_haute | sous_borne | sur_borne |
| --- | --- | --- | --- | --- |
| prb_dl | 32.5 | 220.5 | 3.0 | 3.0 |
| prb_ul | -585.875 | 12727.125 | 0.0 | 19.0 |
| volume_dl | -4.5 | 15.5 | 0.0 | 0.0 |
| volume_ul | -677.0 | 2731.0 | 0.0 | 40.0 |
| delay_dl | -2.71 | 16.25 | 0.0 | 0.0 |
| throughput_dl | -352.65 | 587.75 | 0.0 | 110.0 |
| throughput_ul | -678.715 | 2755.425 | 0.0 | 40.0 |

## 3. Distribution, QoS et gestion des ressources radio

Les statistiques utilisent les unités source, faute de confirmation des unités physiques KPM. L’écart-type utilise n − 1 et le CV vaut 100 × écart-type / moyenne lorsque la moyenne est positive.

| Indicateur | effectif | moyenne | ecart_type | minimum | q1 | mediane | q3 | maximum | iqr | cv_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prb_dl | 1138.0 | 126.593 | 39.98 | 15.0 | 103.0 | 130.0 | 150.0 | 225.0 | 47.0 | 31.581 |
| prb_ul | 1138.0 | 6248.509 | 2500.157 | 950.0 | 4406.5 | 6167.5 | 7734.75 | 15995.0 | 3328.25 | 40.012 |
| volume_dl | 1138.0 | 5.565 | 3.041 | 0.0 | 3.0 | 7.0 | 8.0 | 8.0 | 5.0 | 54.637 |
| volume_ul | 1138.0 | 1129.144 | 721.581 | 1.0 | 601.0 | 1061.0 | 1453.0 | 4865.0 | 852.0 | 63.905 |
| delay_dl | 1138.0 | 6.878 | 3.173 | 0.17 | 4.4 | 8.92 | 9.14 | 9.99 | 4.74 | 46.133 |
| throughput_dl | 1138.0 | 146.678 | 260.244 | 0.0 | 0.0 | 0.0 | 235.1 | 1341.5 | 235.1 | 177.426 |
| throughput_ul | 1138.0 | 1142.068 | 726.186 | 1.54 | 609.088 | 1075.24 | 1467.622 | 4901.2 | 858.535 | 63.585 |

Le débit DL compte 771 zéros (67.8 %), ce qui explique sa médiane nulle et contribue à son CV élevé. Le débit et le délai RLC descendant constituent deux indicateurs de QoS distincts. Le délai RLC caractérise une couche du réseau et ne permet pas d’estimer à lui seul le délai applicatif de bout en bout. L’activité observée est propre au profil expérimental.

Le lien PRB UL–débit UL atteint **0.976** en Pearson et **0.990** en Spearman. Le lien volume UL–débit UL atteint 1.000 en Pearson. L’association PRB DL–délai DL atteint 0.668 en Pearson. Pour le RRM, ces liens décrivent l’utilisation de ressources pendant le trafic observé. Le trafic offert et le fonctionnement de l’ordonnanceur peuvent agir conjointement sur les KPI. Ces coefficients ne démontrent aucune relation causale et la dépendance temporelle limite la portée d’une lecture en observations indépendantes.

## 4. Dynamique et périodes de charge relative

La moyenne mobile rétrospective sur 30 s (au moins 15 relevés) fait ressortir les régimes persistants. Voici les corrélations empiriques de Pearson entre une série et sa version décalée, estimées sur les paires disponibles.

| Retard (rangs) | prb_dl | prb_ul | throughput_dl | throughput_ul | delay_dl |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.183 | 0.781 | -0.165 | 0.845 | -0.277 |
| 5 | -0.124 | 0.327 | -0.281 | 0.393 | -0.41 |
| 10 | -0.313 | -0.178 | -0.318 | -0.08 | -0.51 |
| 30 | 0.317 | 0.489 | 0.191 | 0.414 | 0.342 |
| 60 | -0.073 | 0.157 | -0.223 | 0.157 | -0.348 |

Le quantile 90 % de PRB UL donne un seuil descriptif de **9364.0**, en unité source. **114 relevés (10.02 %)** atteignent ou dépassent ce seuil, répartis en **51 épisodes**. Le plus long comprend **16 relevés**. Des épisodes brefs réduisent l’intérêt d’évaluer uniquement la précision globale d’une future classification. Ce quantile décrit une position dans la distribution empirique. Une conclusion sur la congestion demanderait des données sur la capacité, les files et la dégradation de service.

## 5. Préparation de la phase 02

| horizon_s | paires | erreur_max_s | autocorrelation_prb_ul |
| --- | --- | --- | --- |
| 5 | 1133.0 | 0.00096 | 0.326828 |
| 10 | 1128.0 | 0.00101 | -0.177739 |
| 30 | 1108.0 | 0.00109 | 0.489483 |

Les paires indiquent le potentiel brut avant construction des historiques et découpage. L’erreur temporelle maximale mesure l’écart entre l’horizon en secondes et l’intervalle réel de la paire. La cadence permet de tester 5, 10 et 30 s. L’autocorrélation de PRB UL renseigne sur la pertinence de la persistance à chacun de ces horizons. Une trace d’environ 19 min et un seul UE limitent le nombre de situations indépendantes et la généralisation, en particulier pour les épisodes rares et l’horizon le plus long.

Les candidats incluent les PRB retardés, les volumes, les débits et le délai RLC disponibles à l’instant de décision, ainsi que les variations et moyennes mobiles rétrospectives. Tester la persistance comme référence sur les mêmes découpages que les autres méthodes. Réserver la fin de la trace au test et valider sur des blocs chronologiques antérieurs. Purger les fenêtres dont l’instant cible franchit une frontière. Ajuster transformations et seuils sur l’entraînement uniquement. Écarter les variables contemporaines de la cible future et toute mesure iPerf3 dont l’alignement et la disponibilité opérationnelle restent inconnus.

Comparer comme cibles possibles la valeur PRB future, le franchissement d’un quantile calculé sur l’entraînement et le maintien d’une charge relative pendant une durée donnée. Liens avec la QoS, équilibre des classes et nombre d’épisodes par bloc sont à examiner avant de retenir une définition.

## 6. Figures exportées

- Évolution des ressources radio · [PNG](../figures/eda/01_prb_temps.png) · [SVG](../figures/eda/01_prb_temps.svg)
- Évolution des débits · [PNG](../figures/eda/02_debits_temps.png) · [SVG](../figures/eda/02_debits_temps.svg)
- Évolution du délai descendant RLC · [PNG](../figures/eda/03_delai_temps.png) · [SVG](../figures/eda/03_delai_temps.svg)
- Distribution des ressources radio · [PNG](../figures/eda/04_distribution_prb.png) · [SVG](../figures/eda/04_distribution_prb.svg)
- Distribution des débits · [PNG](../figures/eda/05_distribution_debits.png) · [SVG](../figures/eda/05_distribution_debits.svg)
- Dispersion et extrêmes des indicateurs KPM · [PNG](../figures/eda/06_boites_kpi.png) · [SVG](../figures/eda/06_boites_kpi.svg)
- Corrélation de Pearson · [PNG](../figures/eda/07_correlation_pearson.png) · [SVG](../figures/eda/07_correlation_pearson.svg)
- Corrélation de Spearman · [PNG](../figures/eda/08_correlation_spearman.png) · [SVG](../figures/eda/08_correlation_spearman.svg)
- Ressources radio et débit montants · [PNG](../figures/eda/09_prb_debit_ul.png) · [SVG](../figures/eda/09_prb_debit_ul.svg)
- Tendances des indicateurs sur 30 secondes · [PNG](../figures/eda/10_moyennes_mobiles.png) · [SVG](../figures/eda/10_moyennes_mobiles.svg)
- Dépendance temporelle des séries KPM · [PNG](../figures/eda/11_autocorrelation.png) · [SVG](../figures/eda/11_autocorrelation.svg)
- Épisodes de forte utilisation radio montante · [PNG](../figures/eda/12_forte_charge_ul.png) · [SVG](../figures/eda/12_forte_charge_ul.svg)
