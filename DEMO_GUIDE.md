# AI-WiNet 2.0 · Démonstration en 3 à 4 minutes

Depuis la racine du projet dans PowerShell, démarrer le serveur avec la commande suivante.

```powershell
python -m streamlit run app/ai_winet.py
```

Ouvrir l’adresse locale affichée par Streamlit, généralement `http://127.0.0.1:8501`. Vérifier les **2/2 modèles disponibles**, zoomer à **100 %** dans le navigateur, puis revenir à **Overview** après avoir essayé un relevé et réinitialisé la session. L’application charge ses ressources depuis le projet local et l’environnement Python installé.

## Parcours

| Temps | Démonstration |
| --- | --- |
| 0:00–0:28 | **Overview.** Situer le problème de supervision 5G. Montrer la trace UL et les quatre métriques du test réservé. |
| 0:28–0:59 | **Network Analytics.** Présenter la série des PRB UL, puis **Relation PRB–débit**. Sur la trace complète, la corrélation de Pearson vaut 0,976 et varie avec la période sélectionnée. |
| 0:59–1:20 | **Live Intelligence.** Lancer **Lecture** et mettre le replay en **Pause**. Retrouver l’alerte au rang 967 avec **Repères**. Le score de 0,940 concerne le début d’un épisode dans les cinq prochains relevés. La prévision ponctuelle de 6 818,2 PRB UL concerne uniquement le cinquième relevé. Montrer l’inspection recommandée. |
| 1:20–1:49 | Cliquer sur **Pourquoi cette prédiction ?**. Les cinq barres TreeSHAP du classifieur sont exprimées en log-odds. Fermer avec **Échap**. |
| 1:49–2:32 | Charger le rang 973 via **Repères**, puis cliquer sur **Un relevé** pour passer à 974. Présenter la forte utilisation observée et le retour à la surveillance normale. Le repère 1083 illustre la vigilance. |
| 2:32–3:22 | **Results.** Comparer le classifieur à la tendance récente (21/23 épisodes anticipés contre 8/23, avec 7 contre 0 fausses alertes). Ouvrir **Régression** pour montrer le gain de MAE de 55,9 % face à la persistance. Rappeler la portée expérimentale. |

| Repère | État | Point à montrer |
| ---: | --- | --- |
| 967 | Alerte préventive | Score 0,940, au-dessus du seuil de classification de 0,40. |
| 973 | Forte utilisation observée | 10 582 PRB UL, au-dessus du seuil radio relatif de 8 005. Le classifieur est hors de son périmètre à cette origine. |
| 974 | Surveillance normale | Charge observée, score et prévision sous leurs seuils respectifs. |
| 1083 | Vigilance | Score de 0,253 et prévision à t+5 de 9 770,3 PRB UL. |

Le journal présente les résultats rétrospectifs après observation de la fin de la fenêtre. Pour l’illustrer, charger le rang 967, avancer cinq fois avec **Un relevé**, puis ouvrir **Journal** et choisir la décision 967. Le résultat de l’origine 967 apparaît à partir du rang 972. Le panneau **Incidents** retrace les notifications, au nombre d’une par ouverture d’incident.

## Portée scientifique

La trace couvre un seul UE pendant environ 19 minutes. Le seuil radio exprime une forte utilisation relative et le score du classifieur est non recalibré. Les recommandations servent à guider une inspection en mode historique. Les interventions et leur efficacité restent à valider sur le réseau.

## Secours

Un rechargement peut ouvrir une session vierge. Utiliser **Repères** pour retrouver le rang souhaité. Pour relancer la version à six pages avec son thème d’origine, utiliser `./launch_ai_winet.ps1 -Legacy`.

Les [captures 2.0](results/frontend_redesign/screenshots/) sont disponibles pour une présentation hors ligne. Montrer Overview, la série réseau, les captures des rangs 967 et 973 avec le panneau TreeSHAP, puis les deux onglets de Results.
