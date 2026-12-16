# Architecture et exécution

## Couches et frontières

| Couche | Entrée | Comportement et sortie | Preuve |
|---|---|---|---|
| Acquisition expérimentale | Classeur public OAI-KPM | Mesures KPM d’un UE et feuille iPerf3 séparée | [Provenance](../report/resources/DATASET_PROVENANCE.md), phase 01 |
| Préparation hors ligne | Feuille KPM | Horodatage UTC interprété, ordre chronologique, CSV propre | Notebook 01, rapport qualité |
| Préparation causale | Historique de 21 observations | 23 variables ordonnées, retenues sur développement | models/phase03_features.py, build_features |
| Intelligence artificielle | Matrice ordonnée | Score d’épisode et prévision ponctuelle | modèles Joblib, manifeste de phase 04 |
| Explicabilité | Booster XGBoost | Base, contributions et sortie additive | models/explainability.py, LockedExplainer |
| Décision | Charge actuelle, sorties et disponibilité | État, justification, recommandations, journal et incidents | models/decision_engine.py, DecisionEngine |
| Services | CSV, JSON, rang, session | Chargement, inférence ponctuelle, séquencement et instantané | app/services |
| Présentation | Artefacts historiques ou instantané de session | Widgets Streamlit, graphes Plotly, tableaux, exports | app/views, app/components, app/assets |

Les fichiers d’évaluation alimentent la présentation historique et le dévoilement. Les cibles des fichiers de prédiction ne sont jamais transmises à build_features ni à decide. Le classeur source et les notebooks ne sont pas lus par le serveur Streamlit. Le moteur ne dépend pas de Streamlit. Dans le replay, la vue appelle un service d’ordonnancement indépendant et transmet au composant client une seule charge visuelle bâtie sur l’origine retenue.

## Cycle de rendu et navigation

main ajoute la racine au chemin Python, configure la page, charge CSS et disponibilité des deux modèles, puis distribue le contrôle à la vue choisie. sidebar initialise l’identifiant depuis la query string et la radio met à jour la session. goto met le replay en pause en quittant la page. Le widget de vitesse retrouve son choix depuis ReplaySession au retour. La reconstruction d’un repère est volontairement séquentielle afin de restaurer l’historique des incidents.

read_csv et read_json utilisent cache_data. Le parseur est résolu depuis ROOT et les valeurs rendues sont des copies gérées par Streamlit. model_service maintient un cache de ressources pour les explicateurs de santé et XAI, avec identité attendue et révision taille/mtime du fichier. DecisionEngine.load crée ses propres explicateurs pour la session. La page prédictive crée un moteur temporaire à chaque origine rendue. Le lecteur et son journal vivent dans session_state. Une déconnexion perd l’état, contrairement à une navigation interne.

## Itération du replay

1. Un callback démarre, met en pause, avance, réinitialise ou reconstruit la session. Pendant la lecture, le fragment est programmé à 0,2 s.
2. tick compare l’horloge monotone à l’échéance. La reprise traite un rang au premier tick échu, même après un délai. Les ticks suivants rattrapent au plus dix rangs. Les vitesses modifient l’intervalle médian divisé par 1, 2, 5 ou 10. Une image peut couvrir plusieurs décisions.
3. step détermine le rang suivant et envoie une tranche inclusive de 21 lignes. decide valide les timestamps, l’UE, les entrées finies, puis construit les variables et calcule sorties et contributions.
4. Le moteur met à jour le journal et les incidents. snapshot vérifie la concordance curseur–journal, extrait les mesures et gèle les références de décision, d’historique et d’incident. Les résultats dévoilés sont calculés séparément pour ce rendu.
5. frame_payload sérialise progression, état, cartes, série observée, point futur, recommandations et incident courant. Le JavaScript monte le prochain graphe hors vue, utilise un jeton de génération par racine et publie le panneau par replaceChildren. Plotly provient du paquet local via le gestionnaire média.
6. Les onglets d’inspection utilisent le même instantané serveur. Leurs deltas Streamlit restent séparés du panneau atomique. En fin de trace, le fragment relance la page sans timer et affiche le bilan.

L’anomalie historique 972–973 était un mélange visuel de deltas de deux rendus, observable dans la capture de phase 07. La décision du moteur et les données du journal étaient correctes. Le test de non-régression contrôle le contenu sérialisé et les cas frontière. La phase 08 a validé la transition dans Chrome aux quatre vitesses. Le présent audit réexécute les tests et produit des preuves navigateur séparées. L’atomicité s’applique au composant principal et non à la page entière. Un rendu obsolète peut être écarté et certaines images intermédiaires peuvent être omises.

## Incidents et causalité

Une décision représente une origine. Une alerte est l’état ALERTE PRÉVENTIVE. Le moteur ouvre un incident au premier rang d’une suite d’alertes de rangs consécutifs. Un changement d’état ou un saut clôt l’incident précédent, avec le rang de constat et le motif. Nouvelle_notification n’est vraie qu’à l’ouverture. La vue montre un indicateur d’ouverture ou d’incident courant et un tableau historique, sans envoi de message externe. Les 67 alertes regroupées donnent 26 incidents opérationnels. Les cinq incidents de fausse alerte sont des regroupements rétrospectifs distincts.

revealed_outcomes filtre les origines déjà journalisées avec horodatage et exige que le rang cible ait été observé. Il extrait les champs rétrospectifs, sans modifier le moteur. Les origines 1133 à 1137 ont un point prévu mais aucun résultat à l’horizon. La vue rétrospective explicite de Predictive Intelligence permet d’examiner les résultats archivés indépendamment de la session. Les garde-fous sont fonctionnels et ne constituent pas une barrière d’accès aux fichiers locaux.

[Index des schémas d’architecture et de séquence](FIGURES_INDEX.md)
