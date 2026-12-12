# AI-WiNet — Predictive Network Intelligence

Prototype académique local de supervision et d’aide à la décision pour des mesures radio 5G expérimentales. Il réutilise les modèles XGBoost, les explications TreeSHAP et la politique de phase 06. La trace publique OAI-KPM contient 1 138 relevés, un UE et environ 19 minutes de mesures.

## Lancement sous Windows

Le projet a été vérifié avec Python 3.15.2 et les versions de `requirements.txt`. Dans PowerShell, depuis la racine du projet, utiliser l’environnement Python des phases précédentes. Un nouvel environnement peut être préparé avec `python -m pip install -r requirements.txt`. Les artefacts Joblib sont destinés à l’environnement scientifique documenté dans `models/model_metadata.json`.

```powershell
python -m streamlit run app/streamlit_app.py
```

Ouvrir l’URL locale annoncée dans le terminal. Streamlit écoute sur la boucle locale et utilise généralement le port 8501 lorsque celui-ci est libre. L’application et ses graphiques utilisent les fichiers du projet et fonctionnent hors ligne.

Lorsque la politique PowerShell locale autorise les scripts, `.\launch_ai_winet.ps1` lance aussi l’application depuis le dossier du projet. La commande standard ci-dessus fonctionne lorsque les scripts PowerShell sont désactivés. Consulter le [guide de démonstration](DEMO_GUIDE.md) et les [captures finales](results/phase08/screenshots/).

## Six vues

| Page | Fonction |
|---|---|
| Command Center | Résultats historiques du test, trace UL et étapes interactives du pipeline |
| Network Analytics | Filtres temporels et UL/DL, distributions, corrélations, statistiques et export CSV |
| Predictive Intelligence | Score à l’origine, prévision ponctuelle à t+5 et vue rétrospective séparée |
| Explainable AI | Classements TreeSHAP et explications locales sur des observations réelles |
| Live Replay | Lecture causale, recommandations, incidents, journal et résultats dévoilés à échéance |
| Scientific Evaluation | Protocole, métriques, erreurs, figures existantes et comptes rendus |

## Replay historique

Le replay couvre les rangs 967 à 1137. Démarrer, mettre en pause, reprendre ou avancer d’un relevé. La vitesse règle la cadence simulée à 1×, 2×, 5× ou 10×. Les repères de démonstration reconstruisent le journal et les incidents à partir du début, puis s’arrêtent en pause sur le rang sélectionné.

Le moteur reçoit les 21 relevés déjà disponibles, y compris le relevé courant. Les observations antérieures au test initialisent le premier historique. Un fragment Streamlit égrène les décisions par lots bornés. L’instance du moteur appartient à la session. Une alerte ajoute une notification seulement à l’ouverture d’un incident. Les champs rétrospectifs restent masqués jusqu’à l’observation de la fin de l’horizon. Les cinq dernières origines gardent leurs prévisions et leurs cibles restent hors de la trace.

La supervision publie en une seule mise à jour la progression, l’état, les KPI, le graphique et les recommandations issus du même rang. Plotly est fourni par le paquet Python installé et le graphique est composé avant la publication de l’instantané.

## Architecture

- `app/streamlit_app.py` configure la navigation et les vues.
- `app/views/` regroupe les six pages. `app/components/` contient les composants visuels et Plotly.
- `app/services/` lit les données immuables, vérifie les modèles et cadence le replay par session.
- `models/` contient les modèles et les modules causaux, XAI et décision des phases précédentes.
- `results/` et `figures/` conservent les artefacts scientifiques. `results/phase07/` documente la validation de l’application.

## Résultats et portée

Sur le test réservé, le classifieur atteint un F1 de 0,857 et anticipe 21 des 23 épisodes éligibles. Le régresseur réduit la MAE de 55,9 % par rapport à la persistance et sous-estime encore certains pics. Les chiffres affichés dans l’application proviennent des exports scientifiques.

Le seuil de 8 005 indique une forte utilisation relative. Les unités physiques de plusieurs KPI, la généralisation des modèles et l’efficacité d’une intervention restent à confirmer. Le replay réutilise une courte trace historique corrélée. Les recommandations sont des pistes d’inspection RRM et QoS.

## Tests

```powershell
python -B -m unittest discover -s tests -v
```

La suite couvre le moteur, le scheduler, l’isolation des sessions, l’absence de fuite temporelle et les interactions Streamlit.
