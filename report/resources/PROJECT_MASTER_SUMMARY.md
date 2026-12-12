# AI-WiNet — Synthèse scientifique de référence

## 1. Problématique et contributions

AI-WiNet étudie deux tâches de supervision à court terme sur une trace radio 5G expérimentale. À charge montante courante basse, peut-on anticiper un épisode de forte utilisation relative dans les cinq prochains relevés ? Peut-on aussi prévoir le niveau de PRB UL qui sera observé au cinquième relevé futur ? Les contributions sont un protocole chronologique avec purge des frontières, une comparaison à des références simples, une évaluation par origine et par épisode, des explications TreeSHAP vérifiées et un prototype de replay causal avec politique d’aide à l’inspection. Le critère radio représente l’utilisation relative dans cette trace.

## 2. Phases et preuves

| Phase | Contribution | Compte rendu |
|---|---|---|
| 01 | Audit du classeur, préparation et description statistique | [Exploration](results/EDA_SUMMARY.md) |
| 02 | Variables causales, cibles candidates, références et éligibilité | [Variables](results/phase02/PHASE02_SUMMARY.md) |
| 03 | Sélection sur blocs de développement, validation et verrouillage | [Modélisation](results/phase03/PHASE03_SUMMARY.md) |
| 04 | Évaluation finale sur le bloc réservé | [Test](results/phase04/PHASE04_SUMMARY.md) |
| 05 | Décompositions globales et locales | [Explicabilité](results/phase05/PHASE05_SUMMARY.md) |
| 06 | Règles de décision et rejeu du bloc test | [Moteur](results/phase06/PHASE06_SUMMARY.md) |
| 07 | Interface Streamlit à six vues | [Application](results/phase07/PHASE07_SUMMARY.md) |
| 08 | Rendu atomique du replay, vérifications et démo | [Audit final](results/phase08/PHASE08_SUMMARY.md) |

## 3. Données, préparation et exploration

La [note de provenance](DATASET_PROVENANCE.md) distingue le dépôt public et le périmètre mesuré localement. L’analyse comprend 1 138 relevés KPM d’un seul UE sur 1 136,99875 s, soit environ 18 min 57 s. L’intervalle médian est de 1 s et les écarts se situent entre 0,999310 et 1,000800 s. Les dix champs KPM documentés sont complets, finis et non négatifs. Aucun doublon intégral. Une colonne annexe renseignée une seule fois a été écartée. Les extrêmes ont été conservés. La feuille iPerf3 contient 840 lignes espacées de 60 s et son origine commune avec les KPM demeure non vérifiée.

La colonne `Latency` a été interprétée comme un horodatage Unix en microsecondes à partir de l’ordre de grandeur et des incréments. Le délai DL est issu de `DRB.RlcSduDelayDl`. Les KPI restent en unités source. Avec l’horodatage brut \(T_t\), le temps écoulé vaut \(s_t=(T_t-T_0)/10^6\).

Les résumés descriptifs calculent \(\bar x=n^{-1}\sum_i x_i\), l’écart-type échantillonnal \(s_x=\sqrt{\sum_i(x_i-\bar x)^2/(n-1)}\), les quartiles, \(IQR=Q_3-Q_1\) et \(CV=100s_x/\bar x\) pour une moyenne positive. Les bornes de Tukey sont \(Q_1-1,5IQR\) et \(Q_3+1,5IQR\). Le Pearson correspond à la covariance normalisée, le Spearman au Pearson des rangs et l’autocorrélation empirique au Pearson des paires décalées.

- PRB UL–débit UL sur la trace complète · Pearson 0,976, Spearman 0,990.
- Débit DL nul sur 771 relevés, soit 67,8 %.
- Q90 descriptif sur la trace complète · 9 364, avec 114 relevés dans 51 épisodes. Ce repère d’exploration est distinct du seuil opérationnel de 8 005 appris sur le premier bloc.

## 4. Protocole temporel, variables et cibles

| Bloc | Rangs bruts inclus | Relevés | Classification | Régression |
|---|---|---:|---:|---:|
| Entraînement | 0–795 | 796 | 610 | 771 |
| Validation | 796–966 | 171 | 125 | 166 |
| Test | 967–1137 | 171 | 123 | 166 |

Le découpage repose sur les frontières entières de 70 % et 85 %. Pour un bloc de fin exclusive \(b\), une origine évaluée respecte \(t+h<b\). Le premier rang exploitable est 20. L’historique est disponible de \(t-20\) à \(t\), y compris les relevés antérieurs à une frontière lorsqu’ils étaient déjà connus. La classification filtre en plus la charge actuelle. Les rangs et horodatages absolus servent uniquement à l’audit. Les contrôles perturbent le futur et comparent les préfixes, vérifient la purge et l’alignement des cibles.

Pour un KPI \(x\), on emploie des retards \(x_{t-k}\), des différences \(x_t-x_{t-k}\), des statistiques de fenêtres rétrospectives sur \([t-w+1,t]\) et une pente \((x_t-x_{t-5})/(s_t-s_{t-5})\). Moyennes, écarts-types échantillonnaux, maximums et médianes interviennent dans le schéma final. La phase 02 examine 170 candidats, avec un seuil de redondance \(|r|\ge0,98\) sur l’entraînement, et conserve deux schémas comparés de 9 et 23 variables. Les listes ordonnées, formules individuelles et décisions sont fournies dans le [dictionnaire](results/phase02/feature_dictionary.csv) et la [configuration](results/phase02/feature_config.json).

Soit \(u_t\) la valeur PRB UL, \(h=5\) et \(\tau=Q_{0,80}(u_{\mathrm{train}})=8\,005\). Les candidats ont comparé les horizons 5, 10 et 30 et les quantiles d’entraînement 75 %, 80 % et 90 %.

- Cible A exploratoire · \(1[u_{t+h}\ge\tau]\).
- Cible B retenue · \(y_t=1[\max_{1\le k\le h}u_{t+k}\ge\tau]\), conditionnée à \(u_t<\tau\).
- Cible de régression · \(z_t=u_{t+5}\), sur toutes les origines temporellement admissibles.
- Alerte du classifieur · \(1[p_t\ge0,40]\). La valeur 0,40 est un seuil de score et celui de 8 005 un seuil radio relatif.

Références utilisées en test. Classe majoritaire d’entraînement, persistance de l’état courant et référence toujours positive en classification. Pour la tendance, \(d_t=(u_t-u_{t-4})/4\) et \(g_t(k)=u_t+0,5kd_t\). L’alerte de tendance vaut \(1[\max(g_t(1),g_t(5))\ge\tau]\). En régression, la persistance donne \(u_t\), la moyenne mobile donne \(\sum_{j=0}^4u_{t-j}/5\) et la tendance donne \(g_t(5)\).

## 5. Sélection, modèles définitifs et formules d’évaluation

Trois blocs croissants internes à l’entraînement, avec purge, comparent 24 configurations de classification et 18 de régression. Les candidats incluent logistique ou Ridge, forêt aléatoire et XGBoost, avec les deux schémas de variables. Le tri interne repose sur l’exactitude équilibrée à 0,5 ou la MAE. Le seuil de décision est recherché de 0,20 à 0,80 par pas de 0,05 sur les prédictions internes hors échantillon. La validation externe compare les finalistes. Les choix initiaux de seuil radio et de schémas s’appuient sur l’entraînement complet, ce qui limite l’interprétation indépendante des folds internes. Le test est ouvert en phase 04 après verrouillage.

Les deux modèles XGBoost finaux utilisent 23 variables et les paramètres communs suivants. `n_estimators=140`, `max_depth=3`, `learning_rate=0.06`, `min_child_weight=3`, `reg_lambda=3`, `subsample=1`, `colsample_bytree=1`, `random_state=42`, `n_jobs=1` et `tree_method=hist`. Le classifieur suit `eval_metric=logloss` et le régresseur `objective=reg:squarederror`. Les modèles finaux utilisent uniquement l’entraînement et aucune standardisation. Les métadonnées complètes et empreintes sont dans le [manifeste](results/phase04/final_model_manifest.json).

Avec \(VP,VN,FP,FN\), l’exactitude vaut \((VP+VN)/n\), la précision \(VP/(VP+FP)\), le rappel \(VP/(VP+FN)\), la spécificité \(VN/(VN+FP)\). L’exactitude équilibrée est la moyenne du rappel et de la spécificité. \(F_1=2VP/(2VP+FP+FN)\). L’AUC ROC résume la discrimination sur les seuils de score. L’Average Precision agrège la précision pondérée par les incréments de rappel. Le score de Brier vaut \(\sum_i(p_i-y_i)^2/n\).

La mesure de suivi logloss vaut \(-n^{-1}\sum_i[y_i\log p_i+(1-y_i)\log(1-p_i)]\). L’objectif quadratique du régresseur pénalise \((\hat z_i-z_i)^2\). Ces fonctions se distinguent des critères de sélection par exactitude équilibrée et MAE.

Avec \(e_i=\hat z_i-z_i\), \(\mathrm{MAE}=\sum_i|e_i|/n\), \(\mathrm{RMSE}=\sqrt{\sum_i e_i^2/n}\), \(R^2=1-\sum_i e_i^2/\sum_i(z_i-\bar z)^2\) et \(\mathrm{biais}=\sum_i e_i/n\). Le gain face à la persistance vaut \(100(1-\mathrm{MAE}_{modèle}/\mathrm{MAE}_{persistance})\). Les métriques des pics retiennent \(z_i\ge\tau\).

Un épisode est une suite de hauts relevés contigus. Chaque alerte est attribuée au premier début éligible dans sa fenêtre. Le rappel événementiel vaut épisodes anticipés / débuts éligibles. L’avance d’un début anticipé \(e\) vaut \(s_e-s_{t_\mathrm{première\ alerte}}\). La déduplication donne une avance par début. Les incidents de fausse alerte agrègent des faux positifs aux rangs bruts contigus.

## 6. Résultats de référence

| Métrique du modèle verrouillé | Validation | Test |
|---|---:|---:|
| F1 | 0,871 | 0,857 |
| Exactitude équilibrée | 0,876 | 0,841 |
| Épisodes anticipés | 17/17 | 21/23 |
| Faux positifs par origine | 12 | 7 |
| Incidents de fausse alerte | 7 | 5 |
| MAE | 926,4 | 1 019,7 |
| RMSE | 1 319,2 | 1 536,8 |
| Biais pendant les pics | −1 325,7 | −1 406,6 |

Sur le test, la matrice du classifieur à 0,40 est \(\bigl[\begin{smallmatrix}43&7\\13&60\end{smallmatrix}\bigr]\) avec lignes réel négatif/positif et colonnes prédit négatif/positif. Exactitude 0,837, précision 0,896, rappel 0,822, spécificité 0,860, ROC-AUC 0,937, Average Precision 0,936, Brier 0,113. La tendance récente anticipe 8/23 débuts avec 0 faux positif, contre 21/23 et 7 pour XGBoost. L’avance médiane est 3,0 s contre 1,5 s. Le seuil secondaire de 0,50 conserve 21 épisodes avec 4 faux positifs lors du test. La configuration principale reste celle verrouillée à 0,40.

En régression, la persistance affiche une MAE de 2 314,3 contre 1 019,7 pour XGBoost, soit 55,9 % de réduction. \(R^2=0,644\). Sur 48 cibles élevées, la MAE vaut 1 637,0 et le biais −1 406,6. Au rang cible 1122, 14 015 sont observés pour environ 8 109,7 prévus. La prévalence des origines positives passe de 46,4 % en validation à 59,3 % en test. Les scores se lisent avec cette différence de population et la dépendance temporelle, sans lui attribuer à elle seule la baisse.

## 7. TreeSHAP, décision et vérification logicielle

La décomposition utilisée est \(f(x)=\phi_0+\sum_{j=1}^{23}\phi_j\). En classification, \(f\) est le score brut en log-odds, \(p=1/(1+e^{-f(x)})\), sans recalibrage. En régression, \(f\) est la prévision en unité source. L’importance globale est \(n^{-1}\sum_i|\phi_{ij}|\), par modèle et par population. Les contributions natives et SHAP 0.54.1 concordent sur les 289 origines du test. Les écarts maximaux de reconstruction sur le test sont \(1,65\,10^{-7}\) après sigmoïde et 0,00512 en unité source pour la régression. Le débit UL instantané domine le classifieur, tandis que l’écart-type UL sur 20 relevés domine le régresseur. Les contributions signalent ce que le modèle exploite, avec des interactions et des entrées corrélées.

La politique AI-WiNet-1.0 applique dans l’ordre technique l’indisponibilité si une entrée requise est invalide, puis la forte utilisation observée si \(u_t\ge\tau\), l’alerte préventive si le score atteint 0,40, la vigilance si la prévision ponctuelle atteint \(\tau\), sinon la surveillance normale. Le classifieur est hors périmètre en forte utilisation observée. Le replay produit 171 décisions, soit 55 normales, 1 vigilance, 67 alertes, 48 fortes utilisations et 0 indisponibilité. Les 67 alertes ouvrent 26 incidents opérationnels. Les cinq dernières origines disposent d’une prévision avec une cible hors trace. Le journal et les recommandations sont isolés des vérités futures.

La phase 08 publie l’état, les KPI, le graphique et les recommandations d’un même rang de façon atomique. L’audit enregistre 26 tests réussis, 24 empreintes concordantes et les vérifications Chrome des six vues à deux résolutions, des quatre vitesses et du replay complet. Les [contrôles finaux](results/phase08/final_checks.json) et le [guide](DEMO_GUIDE.md) documentent la démonstration.

## 8. Limites et choix de rédaction

La trace est courte, issue d’un seul UE et d’un banc expérimental. Les observations et les fenêtres se recouvrent. Le test est chronologiquement réservé mais appartient à la même trace, et le nombre de débuts reste limité. L’origine de l’horloge et les unités physiques des KPI restent partiellement documentées. Un résultat d’utilisation relative ne démontre ni congestion ni saturation. Le prototype ne mesure aucun effet causal d’une recommandation ni un gain opérationnel de QoS. Il est pertinent de présenter la régression comme une prévision ponctuelle et les sorties de classification comme des scores non recalibrés. Les résultats de test en phase 04 font référence pour les conclusions définitives. Voir l’[index des figures](FIGURES_INDEX.md) pour distinguer exploration, sélection, test, explications et démonstration.
