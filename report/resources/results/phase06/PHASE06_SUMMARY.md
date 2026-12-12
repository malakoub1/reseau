# AI-WiNet — Phase 06 · Moteur d’aide à la décision

## 1. Architecture et règles

Le moteur applique six opérations dans l’ordre causal. Il valide un historique de 21 relevés, construit les 23 variables avec le module existant, applique les modèles verrouillés avec TreeSHAP, détermine l’état, génère des recommandations et journalise. Le classifieur intervient sous 8 005 uniquement. Le régresseur prévoit un point à t+5. Le désaccord possible entre modèle événementiel et modèle ponctuel est pris en charge par la priorité de l’alerte sur la vigilance.

| État | Condition après validation |
| --- | --- |
| Forte utilisation observée | PRB UL actuels ≥ 8 005, classifieur hors périmètre |
| Alerte préventive | PRB UL actuels < 8 005 et score ≥ 0,40, quelle que soit la prévision |
| Vigilance | PRB UL actuels < 8 005, score < 0,40 et prévision à t+5 ≥ 8 005 |
| Surveillance normale | PRB UL actuels < 8 005, score < 0,40 et prévision à t+5 < 8 005 |
| Indisponible | Historique, données ou inférence requis indisponibles |

En alerte, les contributions locales du classifieur orientent les pistes d’inspection. En vigilance ou sous forte utilisation observée, le moteur utilise celles du régresseur. Il indique leur signe sur l’échelle expliquée. Les explications sont en log-odds pour le classifieur et en unité source PRB UL pour le régresseur. La surveillance normale conserve des recommandations de collecte. Les scores ne sont pas recalibrés.

## 2. Replay exploratoire

Le bloc est rejoué aux rangs 967 à 1137. Les recalculs concordent exactement avec les **123 scores et alertes** et les **166 prévisions** évaluables de la phase 04. La politique a été définie après l’évaluation des modèles. Ce rejeu montre le comportement du prototype sur la trace.

| État | Décisions | Part du replay |
| --- | --- | --- |
| Surveillance normale | 55 | 32.2% |
| Vigilance | 1 | 0.6% |
| Alerte préventive | 67 | 39.2% |
| Forte utilisation observée | 48 | 28.1% |
| Indisponible | 0 | 0.0% |

Les **67 alertes individuelles** ouvrent **26 incidents opérationnels**, dont 26 clos et 0 ouvert(s) à la fin du replay. Seule la première alerte de chaque incident déclenche une notification. Une interruption d’état ou de rang clôt la suite au dernier rang d’alerte. Les **5 incidents de fausse alerte** de phase 04 sont des regroupements rétrospectifs de faux positifs. Un incident opérationnel peut contenir plusieurs alertes dont les issues diffèrent. Les fichiers opérationnels n’attribuent aucune vérité ex ante à ces alertes.

Les rangs **1133 à 1137** ont une prévision, mais leur fin de fenêtre dépasse la trace. La figure chronologique les signale en gris. Le journal n’inclut aucune cible ni erreur mesurée après l’origine.

## 3. Exemples réels

| Rang | État | PRB UL actuels | Score | Prévision à t+5 | Recommandation |
| --- | --- | --- | --- | --- | --- |
| 974 | Surveillance normale | 7078 | 0.363 | 3785.7 | Maintenir la surveillance habituelle. |
| 1083 | Vigilance | 3758 | 0.253 | 9770.3 | Examiner la variabilité des PRB UL sur la fenêtre indiquée. |
| 967 | Alerte préventive | 6064 | 0.940 | 6818.2 | Comparer la charge actuelle au relevé historique signalé. |
| 973 | Forte utilisation observée | 10582 | Non applicable | 3748.5 | Examiner la variabilité des PRB UL sur la fenêtre indiquée. |

## 4. Intégration Python et vérification

Le futur dashboard instancie une session par replay avec `DecisionEngine.load()`, puis appelle `decide(history, origin_rank=rank)`, où le dernier relevé du DataFrame est l’origine. L’historique accepté expose les champs KPM et les repères temporels, avec `register` et `ue_id` facultatifs. `Decision.to_dict()` fournit les prévisions, explications sérialisables, recommandations et l’indicateur de notification. `journal()` et `incidents()` renvoient des instantanés immuables. `reset()` remet la session à zéro. `revealed_outcomes(records)` traite séparément les exports de phase 04 et dévoile un résultat quand le relevé de fin de fenêtre est effectivement observé.

Les **11 tests automatisés** réussissent. Ils vérifient les seuils, les désaccords, les états techniques, la cohérence des horodatages, l’inapplicabilité du classifieur, la causalité, le regroupement, le masquage du futur et la concordance avec la phase 04. Les empreintes scientifiques et celles des modèles sont identiques avant et après le rejeu.

## 5. Portée scientifique

AI-WiNet constitue une aide à la décision en supervision radio. Les recommandations sont des pistes d’inspection RRM et QoS. Les données ne démontrent aucune intervention exécutée ni efficacité réelle sur le réseau. Le seuil **8 005** caractérise une forte utilisation relative, sans information de capacité physique permettant d’établir une saturation. Le régresseur sous-estime certains pics. La trace dure environ 19 minutes et couvre un seul UE. Une validation des interventions demanderait un simulateur réseau ou un environnement expérimental indépendant.

## 6. Figures

- Architecture du moteur AI-WiNet · [PNG](../../figures/decision_engine/01_architecture.png) · [SVG](../../figures/decision_engine/01_architecture.svg)
- Ordre de priorité des états opérationnels · [PNG](../../figures/decision_engine/02_politique.png) · [SVG](../../figures/decision_engine/02_politique.svg)
- États et prévisions disponibles à chaque origine du replay · [PNG](../../figures/decision_engine/03_chronologie.png) · [SVG](../../figures/decision_engine/03_chronologie.svg)
- Répartition des décisions et des incidents du replay · [PNG](../../figures/decision_engine/04_repartition.png) · [SVG](../../figures/decision_engine/04_repartition.svg)
