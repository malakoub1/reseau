# Inventaire du frontend

| Interface précédente | Décision | Parcours 2.0 | Motif |
| --- | --- | --- | --- |
| Command Center, trace et six métriques | Simplifier | Overview conserve la trace radio, le F1, les épisodes, le gain de MAE et l’avance médiane | Quatre résultats distincts et un seul appel à la supervision |
| Pipeline à sept étapes avec sélecteur | Simplifier | Chaîne compacte sous la trace | Situer les contributions sans détourner de l’action principale |
| Navigation par radio et surfaces sombres | Remplacer | Quatre liens latéraux et une palette claire | Présentation à 100 % et navigation au clavier |
| Multisélection de KPI, direction, lissage, exports et onglets descriptifs | Simplifier | Un KPI, une plage et deux modes de graphique | Donner un objectif clair à chaque interaction |
| Histogrammes, boîtes, matrice complète et statistiques exhaustives | Déplacer | Figures et résultats archivés | Le nuage PRB UL–débit UL suffit à montrer la relation |
| Predictive Intelligence et Live Replay | Fusionner | Live Intelligence, avec commandes et quatre repères | Observation, prédiction et décision proviennent du même instantané |
| Explication locale sur une page indépendante | Fusionner | Panneau TreeSHAP ouvert depuis la prédiction | L’explication reste associée au rang qui l’a produite |
| Sept mesures en permanence | Simplifier | Trois métriques et un état | Se concentrer sur l’observation et les deux sorties du modèle |
| Liste complète d’actions | Simplifier | Recommandation principale et détails à la demande | Mettre en évidence la première inspection proposée par le moteur |
| Journal, incidents et rétrospective affichés ensemble | Fusionner | Journal et incidents à la demande, résultat rétrospectif par rang | Garder la supervision dans le premier écran et préserver la causalité |
| Filtres, exports et tableaux exhaustifs du journal | Retirer de l’interface principale | Version précédente | L’historique compact est suffisant pour la démonstration |
| Scientific Evaluation, courbes et tableaux détaillés | Simplifier | Comparaison de classification, série de régression et importance TreeSHAP à la demande | Donner une lecture rapide des performances et des limites |
| Protocoles, hyperparamètres, figures et comptes rendus téléchargeables | Déplacer | `report/resources/`, `results/phase01–08`, `figures/` | Le mémoire et les archives accueillent les détails scientifiques |

Les six vues précédentes sont accessibles depuis `app/streamlit_app.py`. Le ZIP `AI-WiNet_frontend_before.zip` contient le code, le thème, les guides et la commande de lancement avant la refonte. Le commit de référence est indiqué dans `INTEGRITY_CHECKS.json`.
