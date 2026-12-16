# Audit scientifique

## Données, préparation et périmètre

Le dépôt public CTTCADAPTRU décrit une capture sur un banc 5G OpenAirInterface avec FlexRIC, xApp KPM et iPerf3. La phase de préparation du rapport a vérifié l’identité octet pour octet du classeur amont et du fichier local. Le bloc analysé contient 1 138 observations et un UE sur environ 18 min 57 s. Le pas médian est de 1 s. Le fichier KPM est indépendant de la feuille iPerf3 pour l’évaluation, faute d’alignement temporel vérifié. La feuille KPM contient 11 colonnes brutes, dont une annexe écartée. Les dix champs conservés sont complets. L’export garde 1 138 lignes. La colonne source Latency a été interprétée comme une date Unix en microsecondes à partir de sa magnitude et de ses incréments. Plusieurs unités physiques restent sans confirmation. [Dépôt OAI-KPM](https://github.com/CTTCADAPTRU/OAI-KPM-dataset) · [Note de provenance du projet](../report/resources/DATASET_PROVENANCE.md)

| Bloc | Rangs inclus | Relevés bruts | Origines classification | Origines régression |
|---|---:|---:|---:|---:|
| Entraînement | 0–795 | 796 | 610 | 771 |
| Validation | 796–966 | 171 | 125 | 166 |
| Test | 967–1137 | 171 | 123 | 166 |

Pour une borne finale exclusive \(b\) et \(h=5\), l’origine évaluée respecte \(t+h<b\). L’historique peut franchir une frontière vers le passé. Les seules observations du futur servent à étiqueter et évaluer. Les effectifs 123 et 166 excluent les cinq origines finales, tandis que le replay les prédit sans vérité disponible. Le seuil exploratoire Q90 de 9 364 sur la trace entière appartient à la phase 01. Le seuil opérationnel \(\tau=8\,005\) est le quantile 0,80 de l’entraînement.

## Statistiques et cibles

Pour le temps brut Unix \(T_t\), \(s_t=(T_t-T_0)/10^6\). La vue Analytics utilise moyenne \(\bar x=\sum x_i/n\), écart-type échantillonnal \(s_x=(\sum (x_i-\bar x)^2/(n-1))^{1/2}\), médiane, quartiles et \(IQR=Q_3-Q_1\). Pearson est la covariance normalisée et Spearman le Pearson des rangs. Une moyenne mobile est \(w^{-1}\sum_{j=0}^{w-1}x_{t-j}\) avec fenêtre complète. Le Pearson PRB UL–débit UL sur la trace entière était 0,976. Ces associations ne suffisent pas à identifier les déterminants de la QoS.

Soit \(u_t\) l’usage PRB UL. En classification, \(y_t=1[\max(u_{t+1},\ldots,u_{t+5})\ge\tau]\) pour les origines \(u_t<\tau\). La décision vaut \(1[p_t\ge0,40]\). Pour la régression \(z_t=u_{t+5}\), sur toutes les origines temporellement admissibles. La persistance de régression est \(u_t\), la moyenne mobile utilise les cinq derniers relevés, et la tendance \(g(k)=u_t+0,5k(u_t-u_{t-4})/4\). Cette tendance donne une alerte si \(\max(g(1),g(5))\ge\tau\) et une prévision ponctuelle \(g(5)\). Les autres références de classification sont la majorité, la persistance et la règle toujours positive.

## Modèles, schéma et équivalences

Les recherches ont comparé 24 configurations de classification et 18 de régression sur trois blocs croissants purgés. Les familles comprennent logistique ou Ridge, forêt et XGBoost. L’exactitude équilibrée et la MAE pilotent la sélection interne. Le score de décision final est choisi hors échantillon interne. La validation externe précède le verrouillage et le test réservé. La sélection initiale des schémas et du seuil a utilisé l’entraînement complet, ce qui borne l’indépendance de la validation interne.

| Paramètre | Deux modèles |
|---|---|
| n_estimators, max_depth, learning_rate | 140, 3, 0,06 |
| min_child_weight, reg_lambda | 3, 3 |
| subsample, colsample_bytree | 1, 1 |
| random_state, n_jobs, tree_method | 42, 1, hist |
| Spécifique | Classifieur suivi par logloss, régresseur reg:squarederror |

Les estimateurs finaux n’emploient aucune standardisation. Le schéma ordonné des deux modèles est celui de model_metadata.json et le calcul réutilise build_features. La preuve dynamique reconstruit les 123 scores et 166 prévisions, égaux après conversion au type flottant des sorties du modèle. Le test d’intégration compare aussi les alertes et les empreintes. La transformation de pente est \((x_t-x_{t-5})/(s_t-s_{t-5})\), distincte de la tendance amortie par rang utilisée comme référence. Les statistiques glissantes incluent l’origine. Voir [table des 23 variables](evidence/variables.md).

## Résultats et formules d’évaluation

L’exactitude vaut \((VP+VN)/n\), le rappel \(VP/(VP+FN)\), la précision \(VP/(VP+FP)\), la spécificité \(VN/(VN+FP)\), l’exactitude équilibrée la moyenne du rappel et de la spécificité et \(F_1=2VP/(2VP+FP+FN)\). Le Brier vaut \(\sum(p-y)^2/n\). L’AUC résume le classement selon le seuil et l’AP intègre la précision pondérée par les incréments de rappel. La logloss de suivi applique \(-\sum[y\log p+(1-y)\log(1-p)]/n\).

| Mesure | Résultat |
|---|---:|
| Matrice test XGBoost, ordre VN / FP / FN / VP | 43 / 7 / 13 / 60 |
| Matrice test tendance | 50 / 0 / 62 / 11 |
| F1, exactitude équilibrée, exactitude | 0,857 / 0,841 / 0,837 |
| Précision, rappel, spécificité | 0,896 / 0,822 / 0,860 |
| ROC-AUC, AP, Brier | 0,937 / 0,936 / 0,113 |
| Épisodes anticipés XGBoost et tendance | 21/23 et 8/23 |
| Avance médiane XGBoost et tendance | 3,0 s et 1,5 s |
| MAE XGBoost et persistance | 1 019,7 et 2 314,3 |
| Gain relatif, RMSE, R² | 55,9 %, 1 536,8, 0,644 |
| MAE et biais sur 48 pics | 1 637,0 et −1 406,6 |

Chaque alerte est attribuée au premier début éligible de sa fenêtre. Les alertes sur le même début sont dédupliquées et l’avance est calculée entre le début et la première alerte retenue. Les faux positifs consécutifs constituent cinq incidents rétrospectifs. La validation donne F1 0,871 et MAE 926,4. Leur écart au test s’interprète dans une même trace avec prévalence différente, sans test d’indépendance ni intervalle de confiance. La MAE vaut \(\mathrm{moyenne}|\hat z-z|\), la RMSE \(\sqrt{\mathrm{moyenne}(\hat z-z)^2}\), \(R^2=1-\mathrm{SSE}/\mathrm{SST}\), le biais \(\mathrm{moyenne}(\hat z-z)\). Le gain est \(100(1-\mathrm{MAE}_{XGB}/\mathrm{MAE}_{persistance})\).

## TreeSHAP et cas

LockedExplainer appelle les contributions exactes du booster sur la matrice ordonnée. En classification \(f=\phi_0+\sum_j\phi_j\) est la marge brute et \(p=1/(1+e^{-f})\). En régression cette somme est directement la prévision sur l’échelle source. Le classement global utilise \(\mathrm{moyenne}|\phi_j|\). Les termes signés expliquent une sortie individuelle relativement à une base. Des variables corrélées peuvent redistribuer les attributions. Les 289 origines du test ont été comparées en phase 05 à TreeExplainer, avec un écart maximal de reconstruction de \(1,65\times10^{-7}\) après sigmoïde et 0,00512 pour la régression.

Le rang 998 est un vrai positif avec influence du débit UL. Le rang 1006 est un faux positif malgré un score 0,963. Le retard de 20 relevés et la moyenne sur 10 y contribuent positivement. Le rang 1075 précède le début manqué 1076 avec score 0,371, dominé à la baisse par moyenne et écart-type UL sur 20 relevés. À l’origine 1117, le point cible 1122 vaut 14 015 et la prévision environ 8 109,7. Une attribution locale positive peut accompagner un résidu négatif lorsque les deux se réfèrent à des comparaisons différentes. Les valeurs, toutes les contributions principales et les vérités archivées figurent dans [scénarios JSON](evidence/scenarios.json).

## Règles du moteur

| Priorité | Condition | Sortie et recommandations |
|---:|---|---|
| 1 | Données, historique, variables ou inférence requise indisponibles | Indisponible, contrôler collecte et modèles |
| 2 | Entrées valides, régression finie et charge courante ≥ 8 005 | Forte utilisation observée, vérifier ressources, performances et files selon accès |
| 3 | Charge < 8 005, prévision finie et score valide ≥ 0,40 | Alerte préventive, inspecter ressources UL, trafic et QoS |
| 4 | Charge < 8 005, score valide < 0,40, prévision ≥ 8 005 | Vigilance, renforcer la surveillance et vérifier débit et délai |
| 5 | Charge < 8 005, score valide < 0,40, prévision < 8 005 | Surveillance normale et poursuite de collecte |

Le score valide appartient à [0,1]. Au rang haut, le classifieur est hors périmètre. Un incident n’implique pas que la prévision numérique ait franchi le seuil. L’explication adaptative parcourt les principaux termes et retient le premier non nul correspondant à une famille prise en charge. Le classifieur fournit la piste en alerte et le régresseur en vigilance ou forte utilisation. Cette inspection conserve le signe de la contribution et n’exécute aucun changement de ressource.
