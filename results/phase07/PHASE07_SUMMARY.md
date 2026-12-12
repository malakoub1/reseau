# AI-WiNet — Phase 07 · Application Streamlit

## Application livrée

AI-WiNet propose six vues locales. Command Center présente les résultats du test et le pipeline. Network Analytics permet de filtrer et d’exporter les observations. Predictive Intelligence montre les sorties à l’origine et sépare la consultation rétrospective. Explainable AI donne accès aux contributions globales et locales. Live Replay rejoue la trace en affichant les recommandations et incidents. Scientific Evaluation réunit le protocole, les scores, les erreurs et les figures existantes.

L’interface utilise Streamlit 1.68, Plotly et les données du workspace. Les styles, l’emblème et les graphiques sont servis localement. Le point d’entrée est `app/streamlit_app.py`. Les composants communs, vues et services sont séparés sous `app/`. La configuration locale est dans `.streamlit/config.toml` et les versions sont consignées dans `requirements.txt`.

## Causalité et rejeu

Chaque session charge une instance indépendante de `DecisionEngine`. Le fragment Streamlit cadence les relevés dus par lots bornés. Les commandes de lecture partagent un seul curseur. Un simple rafraîchissement ne journalise pas de nouveau rang. Une recherche rapide reconstruit depuis le premier relevé puis s’arrête en pause. La prévision est un point distinct à t+5. Le moteur contrôle le dévoilement des cibles et erreurs à l’échéance.

| État | Relevés dans un replay complet |
|---|---:|
| Surveillance normale | 55 |
| Vigilance | 1 |
| Alerte préventive | 67 |
| Forte utilisation observée | 48 |
| Indisponible | 0 |
| Total | 171 |

Les 67 alertes préventives ouvrent 26 notifications opérationnelles. Les cinq incidents rétrospectifs de fausse alerte proviennent de l’évaluation de phase 04. Les rangs 1133 à 1137 conservent leur prévision. Leurs cibles dépassent la trace.

## Vérifications

La suite comprend 22 tests, dont les 11 tests du moteur d’origine, sept tests d’intégration Streamlit et quatre tests du scheduler. Elle couvre les six routes, les graphiques, les filtres, les états, les seuils, la causalité, la pause et la reprise, les quatre vitesses, la réinitialisation, l’isolation, les notifications et la concordance avec la phase 06. Les essais synthétiques sont réservés aux tests.

Le contrôle HTTP de disponibilité répond sur `127.0.0.1:8501`. Les artefacts scientifiques et les modèles ont été comparés aux empreintes enregistrées lors des phases précédentes. Les commandes et résultats de vérification sont décrits dans `app_checks.json`.

Les six pages ont été rendues dans Chrome à 1920 × 1080 et à 1366 × 768. Le contrôle navigateur a couvert la vitesse 10×, la pause, la reprise, la fin du replay et l’affichage des origines hors de la trace. Les captures réelles sont dans [screenshots](screenshots/). Une incompatibilité du jeu de données synthétique avec les entiers pandas a été corrigée pendant les tests. Les commandes de lecture et de pause sont traitées par les callbacks natifs de Streamlit.

## Démonstration et portée

Lancer PowerShell depuis la racine du workspace, puis exécuter la commande suivante.

```powershell
python -m streamlit run app/streamlit_app.py
```

Pour une démonstration courte, ouvrir Live Replay et choisir successivement les repères 967, 973, 974 et 1083. Montrer ensuite le journal et sa vue rétrospective. Scientific Evaluation permet de consulter les résultats et d’expliquer les limites de la trace, la sous-estimation des pics et l’écart entre validation et test.

Le prototype tourne en local sur une trace historique. Il fournit des recommandations d’inspection RRM et QoS. Une validation de généralisation ou d’efficacité opérationnelle exige des observations indépendantes et un protocole réseau distinct.
