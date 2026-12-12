# AI-WiNet — Phase 08 · Audit et finalisation

## Synchronisation du Live Replay

La capture de phase 07 affichait la progression et le bandeau du rang 973 avec les KPI, le graphique et les recommandations du rang 972. Le journal de phase 06 confirme les deux décisions et les valeurs correspondantes. Dans l’ancienne vue, le bandeau et les recommandations utilisaient le même objet de décision côté Python. Leur divergence dans la capture localise le mélange au rendu navigateur. Streamlit recevait la progression, le bandeau, les cartes, le graphique Plotly et les recommandations sous forme de mises à jour distinctes.

Après chaque avancement, le service fige un instantané qui lie le journal, la décision, les mesures, l’historique et les incidents. Le composant compose le graphique Plotly à côté du rendu visible, puis remplace en une seule opération le panneau comprenant la progression, le rang, l’état, les KPI, le graphique, les recommandations et la notification éventuelle. Un rendu asynchrone dépassé ne peut pas remplacer un rendu plus récent. La pause conserve les données du rang courant. Le premier tick de reprise avance d’un rang puis réamorce la cadence.

Plotly est servi une fois par l’application locale et réutilisé par les images suivantes, ce qui évite de retransmettre le paquet à chaque rafraîchissement. Quitter le Live Replay met la session en pause. Au retour, rang, journal, incidents et vitesse sont restaurés.

| Rang | Progression | État | PRB UL | Score XGBoost | Prévision t+5 |
|---:|---:|---|---:|---:|---:|
| 972 | 6/171 | Alerte préventive | 7 121 | 0,926 | 8 217,4 |
| 973 | 7/171 | Forte utilisation observée | 10 582 | Non applicable | 3 748,5 |

L’ancienne notification temporaire a cédé la place à un indicateur lié à l’instantané, avec le journal d’incidents séparé. Les résultats rétrospectifs utilisent les libellés « Non applicable », « En attente », « Hors de la trace » et « Indisponible » selon le contexte. Le bilan final reprend les décisions et notifications de la session.

## Interface

- **Command Center** présente les résultats historiques et le diagramme des branches classification et régression reliées à TreeSHAP.
- **Network Analytics** affiche la sélection active, les abréviations, les quartiles et une lecture descriptive des corrélations.
- **Predictive Intelligence** sépare visuellement la fenêtre d’alerte et le point de prévision. Au rang 967, le score d’alerte et la prévision ponctuelle sous le seuil illustrent les deux cibles.
- **Explainable AI** affiche la base, les contributions signées et l’échelle des valeurs.
- **Live Replay** concentre l’état, les KPI, le graphique et les recommandations autour d’un seul rang.
- **Scientific Evaluation** met en regard les résultats historiques et les populations. Les 796, 171 et 171 relevés bruts correspondent à 610, 125 et 123 origines de classification, et à 771, 166 et 166 origines de régression.

## Audit scientifique

Les seuils de 8 005 en unité source et de 0,40, l’horizon de cinq relevés, les 23 variables et l’historique de 21 relevés sont conservés. Les métriques et la matrice de confusion concordent avec les exports de test. Les explications locales de référence ont été comparées aux exports TreeSHAP. Les empreintes des modèles et des artefacts contrôlés sont détaillées dans [final_checks.json](final_checks.json).

Le replay complet retrouve 171 décisions, dont 55 surveillances normales, 1 vigilance, 67 alertes préventives, 48 fortes utilisations observées et 0 indisponible. Le regroupement produit 26 notifications opérationnelles. Les cinq origines finales restent sans cible observable dans la trace. Les cinq incidents de fausse alerte proviennent de l’analyse rétrospective distincte de la phase 04.

## Non-régression et fonctionnement hors ligne

Les 26 tests automatisés réussissent, dont les 22 tests existants et quatre nouveaux tests sur la cohérence des instantanés, les quatre vitesses, l’absence de mesures futures et la conservation de la session.

Les six pages ont été contrôlées dans Chrome à 1920 × 1080 et à 1366 × 768. Les vérifications ont porté sur la transition 972–973 aux vitesses 1×, 2×, 5× et 10×, l’avancement manuel, la pause, la reprise et le changement de page. Le replay automatique à 10× a atteint son bilan final et la vue rétrospective a signalé les cinq cibles hors trace. La résolution externe et les requêtes HTTPS étaient bloquées pendant la vérification. Aucune requête distante n’a été observée.

## Lancement et démonstration

La politique PowerShell de la machine de vérification bloque les scripts `.ps1`. Le lanceur est fourni pour les environnements qui les autorisent. La commande standard démarre le serveur sans changer cette politique.

```powershell
python -m streamlit run app/streamlit_app.py
```

Ouvrir l’URL émise dans le terminal. Le [guide de démonstration](../../DEMO_GUIDE.md) propose un parcours de trois à quatre minutes. Les [captures réelles](screenshots/) servent de secours.
