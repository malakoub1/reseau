# AI-WiNet 2.0 · Refonte de la démonstration

Le point d’entrée `app/ai_winet.py` propose quatre espaces. **Overview** présente le test réservé et la trace UL. **Network Analytics** répond à deux questions avec un seul graphique à la fois, l’évolution d’un KPI et la relation entre PRB UL et débit UL. **Live Intelligence** réunit la relecture, l’état opérationnel, les prévisions, le détail TreeSHAP et les recommandations. **Results** compare les modèles et leurs références sur le test archivé.

L’identité graphique associe un W dessiné par une courbe de mesure et un point bleu qui évoque la prévision. L’indigo est repris dans la navigation active, les boutons principaux et les graphiques analytiques. Le [système de design](DESIGN_SYSTEM.md) réunit les fichiers SVG, PNG et favicon. La version de la refonte avant cet ajustement est conservée dans la [sauvegarde locale](AI-WiNet_2.0_before_identity.zip).

## Intégration

Streamlit fournit les liens de page, les sélecteurs, les onglets et les graphiques statiques. Un composant Streamlit v2 publie les éléments dynamiques de Live Intelligence après construction du graphique Plotly local. Ce point d’intégration répond à la contrainte de la phase 08 sur la synchronisation sans remplacer le serveur ni les services scientifiques.

Le composant affiche l’état du moteur pour le rang courant. Les valeurs graphiques, le point prévu, la recommandation et la progression proviennent d’un seul `ReplaySnapshot`. Le panneau d’explication met la lecture en pause. Le zoom est conservé entre les relevés et réinitialisé lors d’un saut de repère ou d’une réinitialisation. Quitter Live Intelligence met la lecture en pause tout en conservant la vitesse et le journal dans la session.

Le point d’entrée de secours à six pages reste accessible avec `./launch_ai_winet.ps1 -Legacy`. L’état initial du frontend est conservé dans [la sauvegarde locale](AI-WiNet_frontend_before.zip). Le détail des déplacements figure dans [l’inventaire fonctionnel](FEATURE_PRUNING.md).

## Contrôles scientifiques

Les [empreintes avant et après](INTEGRITY_CHECKS.json) correspondent pour chacun des 470 fichiers protégés. Les 26 tests antérieurs ont été réexécutés avec leurs assertions d’origine. Trois tests couvrent la publication du nouveau composant, la présentation de l’état indisponible et le dévoilement des résultats. Le [journal d’exécution](unit-tests.log) contient les 29 résultats.

La transition testée présente le rang 972 avec 7 121 PRB UL, une prévision de 8 217,4 à t+5, un score de 0,926 et une alerte préventive. Au rang 973, elle présente 10 582 PRB UL, une prévision de 3 748,5, un classifieur non applicable et une forte utilisation observée. Le scénario indisponible est couvert avec une mesure historique manquante injectée en mémoire. Le rejeu de la trace valide ne fournit aucun cas indisponible.

À 10×, le rejeu Chrome a traité les 171 relevés. Il a retrouvé 55 surveillances normales, 1 vigilance, 67 alertes préventives, 48 fortes utilisations observées et 26 notifications. Les cinq dernières origines sont hors de la trace pour le résultat à t+5. Une deuxième session Chrome a démarré au premier relevé pendant que la première conservait son journal complet.

## Appréciation du design

| Critère | Appréciation |
| --- | --- |
| Cohérence graphique et typographie | Palette sobre, état toujours libellé, alignement des valeurs. L’interface s’appuie sur la police locale de la machine. |
| Hiérarchie et minimalisme | Un graphique de travail par vue ou onglet. Les tableaux et détails opérationnels s’ouvrent au besoin. |
| Ergonomie et navigation | Quatre destinations, boutons de relecture groupés et détails XAI au même rang. La plupart des commandes avancées de la première version sont disponibles dans le mode de secours. |
| Lisibilité en projection | Les commandes, l’état, le graphique et l’inspection recommandée tiennent à 1366 × 768 à 100 %. Les légendes constituent le texte le plus petit des vues analytiques. La lisibilité à distance dépend du vidéoprojecteur de la salle. |
| Graphiques | Prévision ponctuelle isolée dans Live Intelligence et valeurs alignées sur leur cible dans Results. Les KPI conservent l’unité source lorsque l’unité physique reste à confirmer. |
| Fluidité du replay | Le graphique et les mesures changent ensemble. La vitesse 10× peut grouper plusieurs relevés entre deux images tout en journalisant chaque décision. |
| Pertinence pour la soutenance | Les repères donnent accès aux quatre états observés. Les expériences détaillées et la documentation de phase restent dans les archives. |

Les [captures](screenshots/) et les [contrôles navigateur](FRONTEND_CHECKS.json) accompagnent le [parcours de soutenance](DEMO_FLOW.md). Les captures et mesures de mise en page ont été produites dans Chrome avec accès distant bloqué. La répétition chronométrée prévoit des pauses de lecture et sert de base au déroulé oral.

Pour reproduire les contrôles depuis la racine, `python -B results/frontend_redesign/check_browser.py` utilise Chrome et `websocket-client`. Ajouter `--rehearsal` pour le parcours chronométré. Le chemin de Chrome peut être fourni via `AIWINET_CHROME`.
