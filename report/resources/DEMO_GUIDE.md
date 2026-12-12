# AI-WiNet · Démonstration en 3 à 4 minutes

## Avant la soutenance

Depuis la racine du projet, dans PowerShell, lancer `.\launch_ai_winet.ps1` si les scripts sont autorisés. Si PowerShell bloque le fichier, utiliser directement la commande suivante sans changer la politique Windows.

```powershell
python -m streamlit run app/streamlit_app.py
```

Ouvrir l’URL locale indiquée par Streamlit, généralement `http://127.0.0.1:8501`. Si le port est occupé, utiliser celui annoncé au démarrage. Vérifier le statut **2/2 modèles disponibles**, l’absence de message d’erreur, puis tester un avancement manuel du Live Replay. Réinitialiser la session avant la présentation. Vérifier la lisibilité sur le projecteur à 1920 × 1080 ou 1366 × 768.

## Parcours conseillé

| Temps | Démonstration |
|---|---|
| 0:00–0:35 | **Command Center.** Présenter la trace OAI-KPM et suivre les deux branches XGBoost. Identifier les cartes comme résultats historiques du test. |
| 0:35–1:05 | **Predictive Intelligence, rang 967.** Le score 0,940 indique un épisode dans la fenêtre des cinq prochains relevés. La prévision ponctuelle 6 818,2 reste sous le seuil de 8 005 au dernier relevé. |
| 1:05–2:15 | **Live Replay.** Montrer le rang 967 et la notification d’ouverture. Rejouer jusqu’au rang 973, puis avancer d’un relevé pour montrer le retour à la surveillance normale. Présenter ensuite le cas de vigilance au rang 1083. Montrer que le résultat apparaît à échéance. |
| 2:15–2:55 | **Explainable AI.** Choisir l’onglet local, puis le vrai positif au rang 998 ou la fausse alerte au rang 1006. Le rang 1117 illustre une sous-estimation de pic en régression. |
| 2:55–3:35 | **Scientific Evaluation.** Présenter le découpage chronologique, le F1 de 85,7 %, les 21 épisodes anticipés sur 23, l’avance médiane de 3 s et le gain de MAE de 55,9 % face à la persistance. Mentionner aussi les 7 faux positifs et le biais sur les pics. |

### Repères du Live Replay

| Rang | État | Point à montrer |
|---:|---|---|
| 967 | Alerte préventive | Le score déclenche l’alerte malgré une prévision ponctuelle sous le seuil. |
| 973 | Forte utilisation observée | 10 582 PRB UL, classifieur non applicable. |
| 974 | Surveillance normale | Charge, score et prévision sous leurs seuils. |
| 1083 | Vigilance | Score de 0,253 et prévision ponctuelle de 9 770,3. |

## Limites à rappeler

Une seule trace courte, un seul UE et des observations temporellement dépendantes. Les unités physiques et la généralisation restent à confirmer. Une forte utilisation relative ne démontre pas une congestion. Les recommandations servent à guider l’inspection, et leur efficacité sur un réseau reste à évaluer.

## Secours

Si l’interface ne répond plus, vérifier que le terminal Streamlit est ouvert, puis recharger l’URL exacte qu’il affiche. Si besoin, arrêter avec Ctrl+C et relancer la commande standard. Un nouveau chargement peut ouvrir une session vierge. Utiliser les repères pour retrouver le rang souhaité.

En cas d’impossibilité de relancer, ouvrir les [captures finales](results/phase08/screenshots/) hors ligne. Montrer les captures 972 et 973 pour la transition, puis Scientific Evaluation pour les résultats. Les [résultats définitifs](results/phase04/PHASE04_SUMMARY.md) et le [compte rendu du replay](results/phase06/PHASE06_SUMMARY.md) restent disponibles localement.
