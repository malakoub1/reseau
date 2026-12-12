# Provenance vérifiée du jeu OAI-KPM

## Source primaire

Le dépôt public **CTTCADAPTRU/OAI-KPM-dataset** décrit un banc 5G expérimental OpenAirInterface avec cœur de réseau, gNB, RFSim, FlexRIC et collecte via la xApp KPM. Le trafic est généré avec iPerf3. Le dépôt publie une licence CC0 1.0 Universal. Sources consultées le 11 décembre 2026. [Dépôt et README](https://github.com/CTTCADAPTRU/OAI-KPM-dataset) · [Licence CC0 1.0](https://github.com/CTTCADAPTRU/OAI-KPM-dataset/blob/main/LICENSE)

Le classeur public `20250321_11.17.57_KPM_vs_iper3_1000ms_05_weeks(2).xlsx`, téléchargé en mémoire depuis la branche publique `main`, est identique octet pour octet au fichier local `data/OAI_KPM.xlsx.xlsx`. Taille vérifiée de 156 026 octets et SHA-256 `d570d8c0567b7ec85fd5e3ca865d1cc109dc741583b01d3ee4f1ff964892d30c`. [Classeur dans le dépôt](https://github.com/CTTCADAPTRU/OAI-KPM-dataset/blob/main/20250321_11.17.57_KPM_vs_iper3_1000ms_05_weeks%282%29.xlsx)

## Périmètre effectivement analysé

| Feuille | Contenu |
|---|---|
| KPM Metrics | 1 138 lignes, 11 colonnes brutes, un seul UE |
| iperf3 traffic | 840 lignes, cinq colonnes, cadence de 60 s |
| KPM vs iperf3 | Deux graphiques Excel et aucune table dans les cellules |

Les mesures KPM utilisées couvrent environ 18 min 57 s, avec un pas médian de 1 s. Le README amont évoque cinq semaines et environ 10 080 échantillons. Ce descriptif ne correspond pas à la durée ni à l’effectif de la feuille KPM vérifiée. Le README qualifie `Latency` de latence réseau. AI-WiNet interprète cette colonne comme un horodatage Unix en microsecondes d’après ses valeurs et ses écarts. La provenance de l’horloge et certaines unités physiques restent à confirmer. La feuille iPerf3 reste séparée faute d’origine temporelle commune vérifiée.

Le [rapport de qualité](results/data_quality_report.json) contient l’inventaire et l’empreinte. Le [classeur vérifié](data/OAI_KPM.xlsx.xlsx) et son [export nettoyé](data/OAI_KPM_clean.csv) sont inclus. Le [compte rendu de phase 01](results/EDA_SUMMARY.md) décrit le traitement et les limites.

Référence utilisable dans le rapport · CTTCADAPTRU, *OAI-KPM-dataset*, dépôt public GitHub et classeur expérimental, licence CC0 1.0, consultés le 11 décembre 2026. [Source primaire](https://github.com/CTTCADAPTRU/OAI-KPM-dataset)
