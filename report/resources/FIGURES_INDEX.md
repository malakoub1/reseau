# Index des figures

Les figures scientifiques sont fournies en PNG et SVG. Les captures sont des vues réelles de la phase 08. Les chemins sont relatifs à ce dossier.

## Exploration des KPI

| Figure | Fichiers | Objectif et usage dans le rapport |
|---|---|---|
| Évolution des ressources radio | [PNG](figures/eda/01_prb_temps.png) · [SVG](figures/eda/01_prb_temps.svg) | Suivre la charge DL et UL. Sert à caractériser la dynamique de la trace. |
| Évolution des débits | [PNG](figures/eda/02_debits_temps.png) · [SVG](figures/eda/02_debits_temps.svg) | Comparer les variations de débit des deux directions. Contexte de trafic. |
| Évolution du délai descendant RLC | [PNG](figures/eda/03_delai_temps.png) · [SVG](figures/eda/03_delai_temps.svg) | Situer les fluctuations du délai RLC DL. Indicateur QoS à interpréter en unité source. |
| Distribution des ressources radio | [PNG](figures/eda/04_distribution_prb.png) · [SVG](figures/eda/04_distribution_prb.svg) | Décrire la distribution des PRB. Contexte pour les quantiles. |
| Distribution des débits | [PNG](figures/eda/05_distribution_debits.png) · [SVG](figures/eda/05_distribution_debits.svg) | Montrer la distribution des débits. Étaye la fréquence du débit DL nul. |
| Dispersion et extrêmes des indicateurs KPM | [PNG](figures/eda/06_boites_kpi.png) · [SVG](figures/eda/06_boites_kpi.svg) | Comparer les dispersions et les extrêmes. Documente le choix de conserver ces valeurs. |
| Corrélation de Pearson | [PNG](figures/eda/07_correlation_pearson.png) · [SVG](figures/eda/07_correlation_pearson.svg) | Synthétiser les associations linéaires. Discussion de la redondance. |
| Corrélation de Spearman | [PNG](figures/eda/08_correlation_spearman.png) · [SVG](figures/eda/08_correlation_spearman.svg) | Synthétiser les associations de rang. Complète la lecture de Pearson. |
| Ressources radio et débit montants | [PNG](figures/eda/09_prb_debit_ul.png) · [SVG](figures/eda/09_prb_debit_ul.svg) | Visualiser le lien PRB UL–débit UL. Appuie l’analyse d’association. |
| Tendances des indicateurs sur 30 secondes | [PNG](figures/eda/10_moyennes_mobiles.png) · [SVG](figures/eda/10_moyennes_mobiles.svg) | Lisser les fluctuations à 30 s. Identifie les tendances à l’échelle de la trace. |
| Dépendance temporelle des séries KPM | [PNG](figures/eda/11_autocorrelation.png) · [SVG](figures/eda/11_autocorrelation.svg) | Mesurer la dépendance selon le retard. Justifie le protocole temporel. |
| Épisodes de forte utilisation radio montante | [PNG](figures/eda/12_forte_charge_ul.png) · [SVG](figures/eda/12_forte_charge_ul.svg) | Localiser les épisodes au Q90 descriptif. À distinguer du seuil définitif. |

## Variables, cibles et références

| Figure | Fichiers | Objectif et usage dans le rapport |
|---|---|---|
| Découpage chronologique de la trace KPM | [PNG](figures/feature_engineering/01_decoupage.png) · [SVG](figures/feature_engineering/01_decoupage.svg) | Situer les frontières de développement et de test. Figure de protocole. |
| Seuils d’entraînement appliqués aux séries de développement | [PNG](figures/feature_engineering/02_seuils.png) · [SVG](figures/feature_engineering/02_seuils.svg) | Superposer les seuils appris sur l’entraînement. Documente les candidats de phase 02. |
| Historique disponible à une origine réelle | [PNG](figures/feature_engineering/03_historique.png) · [SVG](figures/feature_engineering/03_historique.svg) | Montrer les relevés déjà disponibles à une origine. Illustre la causalité des entrées. |
| Équilibre des classes par horizon et seuil | [PNG](figures/feature_engineering/04_classes.png) · [SVG](figures/feature_engineering/04_classes.svg) | Comparer les classes selon les horizons et seuils. Éclaire le choix de la formulation. |
| Épisodes de forte utilisation relative en validation | [PNG](figures/feature_engineering/05_episodes.png) · [SVG](figures/feature_engineering/05_episodes.svg) | Repérer les séquences au-dessus du seuil. Définit l’unité événementielle. |
| Origines positives (couleur) et négatives (gris) en validation | [PNG](figures/feature_engineering/06_formulations.png) · [SVG](figures/feature_engineering/06_formulations.svg) | Comparer les cibles A et B sur des origines réelles. Explique le rôle de la fenêtre future. |
| Références en validation · Q80, horizon de 5 relevés | [PNG](figures/feature_engineering/07_baselines.png) · [SVG](figures/feature_engineering/07_baselines.svg) | Comparer les références avant modélisation. Fixe des repères de validation. |
| Erreurs d’alerte depuis une charge basse en validation | [PNG](figures/feature_engineering/08_erreurs.png) · [SVG](figures/feature_engineering/08_erreurs.svg) | Décomposer les erreurs des références à charge basse. Calibre l’interprétation des limites. |
| Redondance des candidats compacts sur l’entraînement | [PNG](figures/feature_engineering/09_redondance.png) · [SVG](figures/feature_engineering/09_redondance.svg) | Visualiser les dépendances entre variables candidates. Justifie le filtrage sur entraînement. |
| Début d’épisode anticipé par la référence de tendance | [PNG](figures/feature_engineering/10_anticipation.png) · [SVG](figures/feature_engineering/10_anticipation.svg) | Illustrer une anticipation par tendance. Explique la mesure d’avance. |

## Sélection et validation externe

| Figure | Fichiers | Objectif et usage dans le rapport |
|---|---|---|
| Scores de classification par origine en validation | [PNG](figures/model_training/classification/01_scores.png) · [SVG](figures/model_training/classification/01_scores.svg) | Comparer les scores par origine en validation. Justifie la sélection du classifieur. |
| Matrices de confusion aux seuils internes | [PNG](figures/model_training/classification/02_confusions.png) · [SVG](figures/model_training/classification/02_confusions.svg) | Montrer les matrices aux seuils internes. Décompose les coûts d’erreur. |
| Discrimination probabiliste en validation | [PNG](figures/model_training/classification/03_probabilites.png) · [SVG](figures/model_training/classification/03_probabilites.svg) | Comparer la discrimination probabiliste. Documente ROC et précision–rappel en validation. |
| Compromis du seuil interne · XGBoost | [PNG](figures/model_training/classification/04_seuil.png) · [SVG](figures/model_training/classification/04_seuil.svg) | Montrer l’effet du seuil sur les erreurs. Justifie le compromis à 0,40. |
| Comparaison des ensembles en validation interne | [PNG](figures/model_training/classification/05_ensembles.png) · [SVG](figures/model_training/classification/05_ensembles.svg) | Comparer les ensembles compact et enrichi. Justifie la taille du schéma retenu. |
| Détection des épisodes et fausses alertes regroupées | [PNG](figures/model_training/classification/06_evenements.png) · [SVG](figures/model_training/classification/06_evenements.svg) | Comparer les débuts anticipés et les fausses alertes regroupées. Complète les scores par origine. |
| Alertes et délais en validation · XGBoost | [PNG](figures/model_training/classification/07_chronologie.png) · [SVG](figures/model_training/classification/07_chronologie.svg) | Situer alertes et avances sur le bloc de validation. Illustre les événements réels du développement. |
| Prévisions ponctuelles à cinq relevés en validation | [PNG](figures/model_training/regression/01_series.png) · [SVG](figures/model_training/regression/01_series.svg) | Tracer les prévisions à leur instant cible. Contrôle le bon alignement à cinq relevés. |
| Erreurs de régression globales et pendant les pics | [PNG](figures/model_training/regression/02_erreurs.png) · [SVG](figures/model_training/regression/02_erreurs.svg) | Comparer erreurs globales et sur les pics. Montre les différences entre modèles. |
| Prévisions et résidus alignés sur la cible · XGBoost | [PNG](figures/model_training/regression/03_residus.png) · [SVG](figures/model_training/regression/03_residus.svg) | Visualiser prévisions et résidus. Diagnostique les limites avant ouverture du test. |

## Évaluation finale et comparaison avec la validation

| Figure | Fichiers | Objectif et usage dans le rapport |
|---|---|---|
| Classification sur le bloc de test | [PNG](figures/final_evaluation/classification/01_scores.png) · [SVG](figures/final_evaluation/classification/01_scores.svg) | Comparer les scores sur le bloc réservé. Figure de résultats définitifs. |
| Matrices de confusion des deux approches principales | [PNG](figures/final_evaluation/classification/02_confusion.png) · [SVG](figures/final_evaluation/classification/02_confusion.svg) | Comparer les erreurs des deux approches principales. Présente les matrices du test. |
| Discrimination des scores XGBoost sur le test | [PNG](figures/final_evaluation/classification/03_discrimination.png) · [SVG](figures/final_evaluation/classification/03_discrimination.svg) | Mesurer la discrimination du score XGBoost. Présente ROC et précision–rappel. |
| Comparaison des modèles verrouillés entre validation et test | [PNG](figures/final_evaluation/summary/01_validation_test.png) · [SVG](figures/final_evaluation/summary/01_validation_test.svg) | Comparer validation et test. Quantifie l’écart entre blocs. |
| Bilan événementiel par méthode sur le test | [PNG](figures/final_evaluation/classification/04_evenements.png) · [SVG](figures/final_evaluation/classification/04_evenements.svg) | Comparer les résultats par événement. Présente le compromis avec les incidents faux. |
| Alertes à leur origine et épisodes observés sur le test | [PNG](figures/final_evaluation/classification/05_chronologie.png) · [SVG](figures/final_evaluation/classification/05_chronologie.svg) | Aligner alertes et épisodes sur le temps. Illustre l’avance effective. |
| Prévisions ponctuelles alignées sur l’instant cible t+5 | [PNG](figures/final_evaluation/regression/01_series.png) · [SVG](figures/final_evaluation/regression/01_series.svg) | Aligner prévisions et valeurs observées à t+5. Montre le caractère ponctuel de la prévision. |
| Erreurs de prévision globales et pendant les hauts relevés | [PNG](figures/final_evaluation/regression/02_erreurs.png) · [SVG](figures/final_evaluation/regression/02_erreurs.svg) | Comparer les erreurs par référence et aux pics. Situe le gain et ses limites. |
| Analyse des résidus et des sous-estimations aux pics | [PNG](figures/final_evaluation/regression/03_residus.png) · [SVG](figures/final_evaluation/regression/03_residus.svg) | Étudier les résidus lors des pics. Étaye le biais de sous-estimation. |
| Compromis d’alerte et dispersion des erreurs aux pics | [PNG](figures/final_evaluation/summary/02_synthese.png) · [SVG](figures/final_evaluation/summary/02_synthese.svg) | Résumer le compromis d’alerte et les erreurs de pic. Utile pour la discussion conjointe. |

## Explicabilité globale et locale

| Figure | Fichiers | Objectif et usage dans le rapport |
|---|---|---|
| Classifieur · Importance globale des variables | [PNG](figures/explainability/classification/01_importance.png) · [SVG](figures/explainability/classification/01_importance.svg) | Classer les entrées du classifieur par contribution absolue. Explique son comportement en log-odds. |
| Régresseur · Importance globale des variables | [PNG](figures/explainability/regression/01_importance.png) · [SVG](figures/explainability/regression/01_importance.svg) | Classer les entrées du régresseur par contribution absolue. Explique le poids de la variabilité UL. |
| Distribution signée des contributions du classifieur | [PNG](figures/explainability/classification/02_distribution.png) · [SVG](figures/explainability/classification/02_distribution.svg) | Montrer la distribution signée des contributions. Complète la seule importance absolue. |
| Décisions correctes · contributions qui augmentent ou réduisent le score | [PNG](figures/explainability/classification/03_decisions.png) · [SVG](figures/explainability/classification/03_decisions.svg) | Expliquer des décisions correctes par les signes. Illustration locale. |
| Erreurs par origine et cas événementiels contrastés | [PNG](figures/explainability/classification/04_erreurs.png) · [SVG](figures/explainability/classification/04_erreurs.svg) | Expliquer erreurs et cas événementiels contrastés. Discussion des limites locales. |
| Prévisions précises et fortes sous-estimations lors des pics | [PNG](figures/explainability/regression/02_cas_regression.png) · [SVG](figures/explainability/regression/02_cas_regression.svg) | Comparer des prévisions précises et des pics sous-estimés. Étaye le diagnostic de régression. |
| Rangs d’importance sur le test pour les deux objectifs | [PNG](figures/explainability/summary/01_comparaison.png) · [SVG](figures/explainability/summary/01_comparaison.svg) | Comparer les rangs entre tâches. Préserve la distinction entre leurs échelles. |

## Moteur de décision et replay

| Figure | Fichiers | Objectif et usage dans le rapport |
|---|---|---|
| Architecture du moteur AI-WiNet | [PNG](figures/decision_engine/01_architecture.png) · [SVG](figures/decision_engine/01_architecture.svg) | Présenter le traitement de la mesure à la décision. Figure d’architecture. |
| Ordre de priorité des états opérationnels | [PNG](figures/decision_engine/02_politique.png) · [SVG](figures/decision_engine/02_politique.svg) | Expliciter la priorité des états. Figure de méthodologie du moteur. |
| États et prévisions disponibles à chaque origine du replay | [PNG](figures/decision_engine/03_chronologie.png) · [SVG](figures/decision_engine/03_chronologie.svg) | Situer états et sorties à leurs origines. Illustre le replay causal. |
| Répartition des décisions et des incidents du replay | [PNG](figures/decision_engine/04_repartition.png) · [SVG](figures/decision_engine/04_repartition.svg) | Distinguer décisions individuelles et incidents regroupés. Figure de bilan du replay. |

## Captures finales de l’application

| Résolution | Fichier | Objectif et usage |
|---|---|---|
| 1 366 × 768 | [1366-01-command-center](results/phase08/screenshots/1366-01-command-center.png) | Command Center · Vue d’ensemble de l’architecture et des KPI historiques. |
| 1 366 × 768 | [1366-02-network-analytics](results/phase08/screenshots/1366-02-network-analytics.png) | Network Analytics · Illustration des filtres et des séries expérimentales. |
| 1 366 × 768 | [1366-03-predictive-intelligence](results/phase08/screenshots/1366-03-predictive-intelligence.png) | Predictive Intelligence · Distinction entre alerte et point à t+5. |
| 1 366 × 768 | [1366-04-explainable-ai](results/phase08/screenshots/1366-04-explainable-ai.png) | Explainable AI · Accès aux contributions TreeSHAP. |
| 1 366 × 768 | [1366-05-live-replay](results/phase08/screenshots/1366-05-live-replay.png) | Live Replay · Vue d’une supervision au même rang. |
| 1 366 × 768 | [1366-06-scientific-evaluation](results/phase08/screenshots/1366-06-scientific-evaluation.png) | Scientific Evaluation · Performances historiques et séparation chronologique. |
| 1 366 × 768 | [1366-transition-972](results/phase08/screenshots/1366-transition-972.png) | Rang 972 · Instantané cohérent de l’alerte préventive. |
| 1 366 × 768 | [1366-transition-973](results/phase08/screenshots/1366-transition-973.png) | Rang 973 · Forte utilisation actuelle et score non applicable. |
| 1 920 × 1 080 | [1920-01-command-center](results/phase08/screenshots/1920-01-command-center.png) | Command Center · Vue d’ensemble de l’architecture et des KPI historiques. |
| 1 920 × 1 080 | [1920-02-network-analytics](results/phase08/screenshots/1920-02-network-analytics.png) | Network Analytics · Illustration des filtres et des séries expérimentales. |
| 1 920 × 1 080 | [1920-03-predictive-intelligence](results/phase08/screenshots/1920-03-predictive-intelligence.png) | Predictive Intelligence · Distinction entre alerte et point à t+5. |
| 1 920 × 1 080 | [1920-04-explainable-ai](results/phase08/screenshots/1920-04-explainable-ai.png) | Explainable AI · Accès aux contributions TreeSHAP. |
| 1 920 × 1 080 | [1920-05-live-replay](results/phase08/screenshots/1920-05-live-replay.png) | Live Replay · Vue d’une supervision au même rang. |
| 1 920 × 1 080 | [1920-06-scientific-evaluation](results/phase08/screenshots/1920-06-scientific-evaluation.png) | Scientific Evaluation · Performances historiques et séparation chronologique. |
| 1 920 × 1 080 | [1920-transition-972](results/phase08/screenshots/1920-transition-972.png) | Rang 972 · Instantané cohérent de l’alerte préventive. |
| 1 920 × 1 080 | [1920-transition-973](results/phase08/screenshots/1920-transition-973.png) | Rang 973 · Forte utilisation actuelle et score non applicable. |
