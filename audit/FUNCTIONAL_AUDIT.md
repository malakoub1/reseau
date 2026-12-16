# Audit fonctionnel des six interfaces

## 1. Command Center

La page sert de point d’entrée pour le jury ou l’analyste. command_center.render obtient les lignes principales de final_metrics.json avec primary_metrics. Les cartes F1 85,7 %, épisodes 21/23, rappel 91,3 %, gain de MAE 55,9 % et avance 3 s sont des résultats historiques du test. La durée et la cadence proviennent du CSV propre. L’horizon approximatif multiplie la cadence médiane par cinq. La courbe découpe les rangs du test et trace les PRB UL avec le seuil radio. Les cartes de contexte présentent 1 138 relevés, un UE, 18 min 57 s et environ 1 s. Le lien vers Live Replay change de vue. Le contrôle segmenté sous Architecture met en relief le nœud et ouvre une description parmi OAI-KPM, variables, classification, régression, TreeSHAP, moteur et dashboard. Le volet repliable présente logiciels, règles et limites, avec un lien vers le protocole. La barre latérale indique le nombre d’artefacts chargeables. Cet indicateur ne mesure pas une connexion au réseau ni une disponibilité continue.

**Vérification** · test_all_six_pages_and_charts, marqueur navigateur 85,7 %, concordance de la source de métriques. Une donnée manquante remonte comme indisponibilité de vue via main.

## 2. Network Analytics

network_analytics.render découpe le CSV par rangs inclusifs. Le choix UL/DL réduit la liste de KPI selon le suffixe. Une sélection vide affiche une consigne et quitte le rendu. L’encadré reprend effectif, rangs, temps UTC, direction et KPI. L’expander définit UL, DL, PRB et RLC. Les séries superposent facultativement une moyenne mobile sur 5, 10, 20 ou 30 relevés, à partir de la tranche filtrée. Les premières fenêtres incomplètes restent manquantes. Le marqueur de hauts relevés s’applique uniquement à la série PRB UL lorsqu’elle est sélectionnée. Les graphiques Plotly acceptent survol, zoom et fonctions de barre d’outils selon le graphique.

Distributions permet de choisir un KPI affiché pour histogramme et boîte. Corrélations calcule Pearson ou Spearman sur les KPI sélectionnés. Le nuage PRB UL–débit UL utilise la tranche temporelle et reste visible même si le sélecteur indique DL. Le texte présente le coefficient correspondant s’il est défini. Statistiques montre effectif, moyenne, écart-type échantillonnal, quartiles, médiane, extrema et IQR. Le premier KPI pilote les cartes et l’interprétation de l’intervalle central. Le CSV contient le rang, l’horodatage, le temps écoulé et les KPI affichés. Il représente la sélection de base, pas les séries mobiles ajoutées au graphique.

**Vérification** · test_analytics_filters_and_download et captures des onglets. Une tranche constante peut produire des coefficients indéfinis. La corrélation décrit une association.

## 3. Predictive Intelligence

Le contrôle numérique choisit une origine du bloc test, y compris 1133–1137. Le radio sélectionne « À l’origine » ou « Analyse rétrospective ». decision_at instancie un moteur isolé et lui fournit au plus 21 relevés jusqu’au rang courant. Le bandeau utilise la décision. Une inférence indisponible produit une erreur explicite. Le classifieur s’applique lorsque les PRB courants sont sous 8 005, avec alerte à partir de 0,40. Son score non recalibré se réfère au début d’un épisode dans les cinq relevés suivants. En forte utilisation, le score est non applicable.

Le régresseur estime la valeur au dernier pas. La persistance est la valeur courante et l’écart affiché est XGBoost moins persistance. Le trait continu représente seulement les mesures accessibles. Un diamant indique le point prévu à t+5, avec repères d’origine et de seuil. La frise dissocie les horizons. Au rang 967, 6 064 PRB UL, score 0,940 et prévision 6 818,2 donnent une alerte malgré une valeur ponctuelle sous 8 005. En mode rétrospectif, reg_export fournit valeur observée et résidu, class_export donne le type et la cible lorsque le rang est admissible. Le cas 967 est un FP rétrospectif. La consultation historique explicite n’intervient pas dans la prédiction.

**Vérification** · tests d’applicabilité et de mode rétrospectif, affichage navigateur de 6 818,2, inférences exportées reproduites. L’inférence isolée recharge les modèles par rendu.

## 4. Explainable AI

Le volet global sélectionne une tâche et affiche le top 10 par importance de test avec la valeur entraînement correspondante. L’expander donne les classements et contributions moyennes par groupe faible/élevé. Le texte identifie les variables communes aux top 5. Le volet local combine un scénario, un rang ajustable et le choix du modèle. choose_case règle le rang et le modèle avant le rendu. La liste inclut 998 VP, 1081 VN, 1006 FP, 975 FN, 1022 avance maximale, 1075 tentative pour épisode manqué, 1117 pic sous-estimé et la saisie libre. explain_at reconstruit les variables et appelle LockedExplainer. Au-dessus du seuil, le classifieur affiche un conseil de basculer sur la régression.

La prédiction, la base et la sortie additive sont affichées. Le diagramme divergent donne les cinq termes de plus grande amplitude. Le tableau repliable donne les 23 contributions et la somme reconstruite. La classification fonctionne en log-odds avant sigmoïde. La régression conserve l’unité source. La mention « cas rétrospectif » porte sur le choix des exemples, les explications locales n’utilisent que l’historique. Les champs rang et modèle peuvent ensuite être modifiés indépendamment du libellé choisi, ce qui peut rendre le libellé du sélecteur trompeur.

**Vérification** · test_xai_case_navigation, exports et contrôle d’additivité de phase 05, capture du volet local.

## 5. Live Replay

L’utilisateur dispose de Démarrer/Reprendre, Mettre en pause, Avancer, Réinitialiser et quatre vitesses. Avancer est indisponible pendant la lecture ou après la fin. Les repères 967, 973, 974 et 1083 reconstruisent les décisions depuis le départ puis arrêtent la lecture. En navigation interne, la pause, la vitesse et l’historique sont conservés. Le panneau montre rang, temps, progression, état, sept cartes, graphe avec origine et marqueur futur, conseils, explication adaptative et expander de cinq contributions. Un indicateur d’incident est visible pour les alertes associées. Le bilan final indique décisions, notifications et origines hors trace.

Journal des décisions permet recherche textuelle sur rang, état ou incident, filtre multi-état, détail d’une décision et export du journal de session complet, indépendamment des filtres. Incidents et notifications montre le début, les rangs, le compteur et le statut, du plus récent au plus ancien. Résultats dévoilés affiche cible de régression, résidu et type de classification lorsque l’horizon est observé. Les libellés d’attente, hors trace, indisponibilité et non-applicabilité sont distincts.

**Vérification** · test complet du replay, tests de pause, reprise, vitesse, non-duplication, isolation et navigation, reproductions de la transition et contrôle des valeurs du journal. Voir [Architecture](ARCHITECTURE.md) pour les mécanismes.

## 6. Scientific Evaluation

Le protocole présente les métriques historiques, la chaîne expérimentale, la séparation chronologique, les populations et les limites. Classification affiche les métriques par modèle, les courbes ROC et précision–rappel recalculées pour XGBoost à partir des prédictions de test, les matrices de tendance et XGBoost, puis les résultats événementiels. La courbe précision–rappel indique la prévalence et la ROC la diagonale. Régression affiche MAE, RMSE, R², biais et comparaisons à la persistance, moyenne et tendance. La figure aligne les courbes sur le rang cible, et colore les résidus élevés selon la cible observée. Validation–test filtre les familles de métriques dans le CSV des écarts. Figures et comptes rendus permet de choisir une phase et une figure PNG, puis de consulter ou télécharger cette image et de télécharger son compte rendu Markdown.

**Vérification** · rapprochement des données test par empreinte et reconstruction, test de rendu et captures des onglets. Les classements et courbes restent descriptifs du bloc réservé. Les limites couvrent notamment la seule trace, l’absence de calibration, la sous-estimation aux pics et l’absence de validation des actions correctives.
