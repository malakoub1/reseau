# Audit final du rapport AI-WiNet V5

## Périmètre et livrables

La V5 est une copie indépendante du projet LaTeX de la V4. Le PDF final conserve la couverture et ses trois logos institutionnels, le logo AI-WiNet, les quatre auteurs, les informations universitaires, le résumé français, les acronymes et les douze chapitres. L’identité graphique bleu nuit et indigo et les résultats déjà validés sont repris.

| Livrable | Contenu vérifié |
| --- | --- |
| [Rapport PDF](AI-WiNet_Rapport_V5_FINAL.pdf) | 50 pages A4, dont 7 pages préliminaires, avec 56 figures et 21 tableaux répertoriés |
| [Projet LaTeX autonome](AI-WiNet_Projet_LaTeX_V5_FINAL.zip) | 108 fichiers, point d’entrée `main.tex` à la racine, dépendances graphiques incluses |
| [Aperçu](AI-WiNet_Apercu_V5.pdf) | 7 planches couvrant les 50 pages physiques |
| [Registre de compilation](controle/livraison.json) | Pagination, nombre de fichiers, contrôle de la copie extraite et empreintes SHA-256 |

Les empreintes du PDF et du ZIP V4 correspondent à leur registre de livraison. Les 470 empreintes d’origine recensées avant la refonte de l’application concordent. Les PNG d’interface dans la V5 sont identiques à ceux du projet V4. Les modifications se trouvent dans `report/V5/`. Aucune exécution d’entraînement, modification du frontend, des modèles, du dataset, des notebooks ou des exports, ni publication externe n’a été effectuée. [Contrôle des valeurs et des empreintes](controle/science.py) · [Sortie des vérifications](controle/science.json) · [Référentiel d’intégrité](../../results/frontend_redesign/INTEGRITY_CHECKS.json)

## Révision éditoriale et graphique

| Partie | Révision par rapport à la V4 |
| --- | --- |
| Chapitre 2, pages 9–10 | La grille temps–fréquence est complétée par le rôle de l’ordonnanceur du gNB, la puissance, les priorités, la capacité et le 5QI. Un schéma vectoriel identifie la surveillance et l’aide à la décision effectivement implémentées, ainsi que l’intervention et la mesure de son effet sur la QoS à étudier. |
| Chapitre 4, pages 12–18 | Les distributions UL/DL, les extrêmes de Tukey, les corrélations, les séries et le lissage sont interprétés avec leurs conséquences pour l’évaluation. Le Q90 descriptif est distingué du Q80 d’entraînement. Les statistiques de toute la trace et les décisions de modélisation ont leurs périmètres propres. |
| Chapitre 10, pages 39–46 | Quatre vues expliquées à partir du frontend courant et sept captures intégrées. L’ancienne page V4 à trois captures est répartie entre la page 41 pour Network Analytics et la page 42 pour les deux vues de Results. Les recadrages LaTeX partent des PNG Chromium 1920 × 1080 et conservent les proportions. |
| Cas 969, pages 44–45 | Explication TreeSHAP véritable, tableau des six relevés, graphique vectoriel, légende dédiée aux observations rétrospectives et explication de ce que les deux modèles prédisent. |
| Chapitre 11, page 47 | L’estimation indicative « TRL 4 » est retirée. Le rejeu d’un prototype sur une trace ne suffit pas à étayer ce classement. La discussion propose des validations multi-UE et multi-cellules, sous ns-3 avec 5G-LENA puis sur données instrumentées, une calibration distincte du test et une éventuelle intégration O-RAN. |
| Chapitre 12 et références, pages 48–49 | La conclusion répond à la problématique sur sa propre page. La bibliographie commence sur une page séparée, avant l’annexe de reproductibilité. |

Le nom « Tableau » est réglé globalement dans le préambule, y compris pour les références automatiques. Les légendes de tableaux précèdent le contenu et celles de figures le suivent. La localisation a porté sur 23 PDF vectoriels parmi 53 SVG examinés. Les changements se limitent aux libellés éditables, notamment les virgules décimales et les termes *logit* et *rejeu*. La comparaison des SVG hors texte confirme que les tracés, les positions et les styles sont identiques. Les décimales ont gardé les mêmes chiffres. Les légendes, graphes et PNG d’interface ont été revus dans le rendu paginé. Les noms d’onglets et le texte des captures conservent l’interface authentique. [Liste des figures localisées](controle/figures.json) · [Traçabilité Chromium des captures](../V4/controle/captures.json) · [Source du tracé au rang 969](controle/cas_969.py)

## Vérification des résultats scientifiques

| Périmètre | Valeurs vérifiées |
| --- | --- |
| Trace KPM | 1 138 relevés, 1 UE, 1 136,99875 s, pas médian de 1 s. Découpage 70/15/15 en 796, 171 et 171 relevés bruts. |
| Exploration | 771 débits DL nuls (67,8 %). Pour PRB UL et débit UL, Pearson 0,976 et Spearman 0,990. Autocorrélations PRB UL aux retards 1 et 5 de 0,781 et 0,327. Les valeurs extrêmes restent dans les séries. |
| Modèles verrouillés | Classifieur et régresseur XGBoost à 23 variables. Historique de 21 observations, origine incluse. Fenêtre de 5 relevés. Seuil radio de 8 005 estimé sur l’entraînement et seuil de décision de 0,40. |
| Classification sur le test | 123 origines. F1 de 0,857, exactitude équilibrée de 0,841. Matrice dans l’ordre VN, FP, FN, VP de 43, 7, 13, 60. |
| Événements sur le test | 21 épisodes anticipés sur 23, soit 91,3 %. Avance médiane de 3 s parmi les épisodes anticipés. 7 faux positifs regroupés rétrospectivement en 5 incidents de fausse alerte. La tendance anticipe 8 épisodes sur 23, avec un F1 de 0,262 et une avance médiane d’environ 1,5 s. |
| Régression sur le test | 166 origines. MAE de 1 019,7 contre 2 314,3 pour la persistance, soit 55,9 % de réduction. R² de 0,644 et biais de −1 406,6 sur 48 cibles hautes, en unité source pour les erreurs. |
| Moteur de décision | 171 décisions. 55 surveillances normales, 1 vigilance, 67 alertes préventives, 48 fortes utilisations et 26 notifications opérationnelles. |

Les données KPM et les métriques ont été recoupées avec le CSV nettoyé, les métadonnées des modèles et les exports des phases 02, 04, 05 et 06. Le gain de MAE et le rappel événementiel se rapportent à des unités d’évaluation distinctes. Le nombre de notifications opérationnelles correspond aux ouvertures d’incident du moteur. Les incidents de fausse alerte sont établis à partir des cibles déjà révélées. [Analyse exploratoire](../../results/EDA_SUMMARY.md) · [Découpage chronologique](../../results/phase02/temporal_split.json) · [Métadonnées des modèles](../../models/model_metadata.json) · [Métriques finales](../../results/phase04/final_metrics.json) · [Synthèse du moteur](../../results/phase06/decision_summary.json)

Au rang 969, les valeurs de la fenêtre sont 7 290 à l’origine, puis 7 363, 6 665, 7 121, 10 582 et 7 078. Le seuil de 8 005 est franchi à `t+4`. Le score de 0,943 dépasse le seuil de classification, tandis que la prévision de 6 832,0 vise `t+5`. Les cinq contributions TreeSHAP affichées sont +1,172, +0,760, +0,603, −0,600 et +0,438. Les 23 contributions ont été vérifiées dans l’export de phase 05. Leur somme, augmentée de la base de −0,117, donne 2,812 en unités de logit aux arrondis près. Les exports de prédictions du test et le journal du rejeu enregistrent des précisions décimales différentes. Leur concordance a été vérifiée à cette résolution.

Au rang 1006, le score de 0,963 engendre une alerte, mais le maximum des cinq observations suivantes atteint 7 980, sous le seuil de 8 005. Le rapport traite ce cas comme un faux positif et précise que la calibration demanderait des données indépendantes. [Prédictions de classification](../../results/phase04/classification_test_predictions.csv) · [Prédictions de régression](../../results/phase04/regression_test_predictions.csv) · [Contributions TreeSHAP](../../results/phase05/classification_shap_values.csv) · [Journal du rejeu](../../results/phase06/decision_log.csv)

## Cohérence avec la soutenance

Le fichier `AI-WiNet _ le voyage d’un signal (1).html` a été consulté dans Téléchargements. Son SHA-256 est `2d8a5703d26da880d22169930cf684bf3ba46f756e74497787b73cd862824816`. Il contient 21 diapositives principales et 5 annexes, contre les 22 principales indiquées dans la consigne. Le défi du rang 969 comprend trois états successifs sur la même diapositive. Le fichier HTML a été laissé intact.

- Les diapositives et notes concordent avec les exports sur les six observations du défi, le score 0,943, le seuil 8 005, le seuil de décision 0,40, les comparaisons de F1 et d’anticipation, les sept faux positifs, les cinq incidents de fausse alerte et le gain de MAE.
- Le quiz du HTML parle de « cinq prochaines secondes ». Le rapport spécifie cinq observations futures. La cadence médiane de 1 s justifie l’approximation orale. La courbe de mise en situation affiche des points schématiques avant le rang 969, puis les six observations exportées à la révélation du défi.
- La note de la diapositive « Deux courbes qui se répondent » contient encore deux indications « à insérer ». Le chapitre 4 fournit la série temporelle des PRB UL/DL et le nuage de points UL issus de la phase 01.
- La diapositive « En direct » embarque une image de la vue Results. La note décrit le passage interactif à Live Intelligence. Le rapport présente les deux vues avec leurs fonctions et leurs captures respectives.
- Le HTML cite également des textes 3GPP et UIT que la V5 ne mobilise pas. Les références du rapport correspondent à ses propres citations. L’interface Results arrondit à 2 s l’avance de la référence de tendance, affichée à 1,5 s dans les notes de soutenance et les exports.

## Références et périmètre de preuve

La bibliographie contient 13 références effectivement citées. Les versions 3GPP consacrées à la grille NR, à NG-RAN et au système 5G ainsi que la description O-RAN sont reliées aux publications officielles. Le module de simulation et le dépôt public sont accessibles directement par leurs liens. [TS 38.211](https://www.etsi.org/deliver/etsi_ts/138200_138299/138211/16.07.00_60/ts_138211v160700p.pdf) · [TS 38.300](https://www.etsi.org/deliver/etsi_ts/138300_138399/138300/16.13.00_60/ts_138300v161300p.pdf) · [TS 23.501](https://www.etsi.org/deliver/etsi_ts/123500_123599/123501/16.20.00_60/ts_123501v162000p.pdf) · [ETSI TS 103 982](https://www.etsi.org/deliver/etsi_ts/103900_103999/103982/14.00.00_60/ts_103982v140000p.pdf) · [5G-LENA](https://apps.nsnam.org/app/nr/) · [OAI-KPM](https://github.com/CTTCADAPTRU/OAI-KPM-dataset)

Les métadonnées des travaux sur les forêts aléatoires, OpenRAN Gym, XGBoost, SHAP et les explications d’arbres ont été vérifiées auprès des publications, actes ou registres bibliographiques correspondants. La référence API documente les contributions natives et leur échelle. [Breiman](https://link.springer.com/article/10.1023/A:1010933404324) · [OpenRAN Gym](https://dblp.dagstuhl.de/rec/conf/wcnc/BonatiPDBM22.html) · [XGBoost](https://dblp.org/rec/conf/kdd/ChenG16.html) · [Actes NeurIPS](https://proceedings.neurips.cc/paper_files/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html) · [TreeSHAP](https://doi.org/10.1038/s42256-019-0138-9) · [API XGBoost](https://xgboost.readthedocs.io/en/stable/python/python_api.html)

La portée expérimentale reste celle d’un banc, d’une trace et d’un UE. Le libellé d’origine de l’horloge et les unités physiques de certaines mesures demeurent des réserves de provenance. Le seuil de PRB définit une forte utilisation relative. La capacité, la congestion, les métriques complètes de QoS et l’effet d’une intervention restent à évaluer. Le prototype produit et explique des recommandations pendant un rejeu historique.

## Compilation et contrôle visuel

- Trois passes pdfLaTeX ont stabilisé le document principal avec MiKTeX. La table des matières, la liste des figures, la liste des tableaux, les citations, les renvois et les 65 signets ont été mis à jour. Le journal final est exempt de renvois indéfinis, caractères manquants et avertissements de débordement. La recherche du marqueur `??` dans le texte extrait est négative. [Journal final](controle/build/main.log)
- Les 50 pages ont été converties en PNG à 105 ppp et parcourues visuellement. Les contrôles ont couvert les pages préliminaires, les équations, les tableaux denses, les ouvertures de chapitre, les captures et leurs légendes, la conclusion, la bibliographie et l’annexe. Les pages remaniées ont été revues après recompilation. Le rendu final ne présente aucune page vide accidentelle. [Planches d’inspection](AI-WiNet_Apercu_V5.pdf)
- L’archive a passé un contrôle ZIP et trois passes depuis un dossier temporaire indépendant. Le texte paginé de la copie extraite est identique à celui de la livraison. Le projet est préparé pour Overleaf avec `main.tex` à la racine, pdfLaTeX, des chemins relatifs, des paquets usuels et des figures PDF/PNG prêtes à compiler. La vérification a été réalisée localement, sans dépôt sur Overleaf. [Journal de la copie extraite](controle/archive-pass-3.log) · [Documentation Overleaf](https://www.overleaf.com/learn/latex/Choosing_a_LaTeX_Compiler)
