# AI-WiNet · Compte rendu de la version V4

## Sources et périmètre

La V3 de référence est le PDF `AI-WiNet_Rapport_V3.pdf` de 56 pages, situé dans le dossier Téléchargements. Ses pages physiques ont chacune été rendues et inspectées. La recherche locale dans le dépôt, les archives et les dossiers de téléchargement et de documents a retrouvé uniquement le PDF. Sa pièce jointe incorporée se nomme `Content Credentials`. L’archive `AI-WiNet_Projet_LaTeX_V3.zip` et le projet source extrait restent à fournir pour recompiler la V3 originale. La V4 utilise un projet LaTeX indépendant, reconstruit à partir de la V3 rendue, du code courant et des artefacts expérimentaux.

Les trois logos institutionnels proviennent des images incorporées à la page de garde V3. Ils sont extraits à leurs dimensions natives et placés proportionnellement. Le nouveau logo AI-WiNet provient des ressources du frontend. Les quatre noms demandés, la Faculté des Sciences de Rabat, le module et l’année universitaire 2026–2027 apparaissent sur la garde. Le document conserve le résumé français et le glossaire.

## Révision éditoriale et scientifique

- Les chapitres 1 à 3 situent la problématique, le RRM, la QoS, les PRB et la place de la supervision historique dans l’architecture O-RAN. Le dictionnaire du chapitre 4 distingue l’horloge inférée, le délai RLC DL et les grandeurs exprimées en unités source.
- Les chapitres 4 à 8 conservent la provenance, les statistiques, les 23 entrées, les développements mathématiques et les comparaisons de validation et de test. Les graphiques d’origine sont intégrés par export vectoriel de leurs SVG. Les illustrations pédagogiques de grille NR, d’O-RAN et de méthodes d’arbres sont vectorielles.
- Les chapitres 9 et 10 décrivent le moteur, les responsabilités des services et les quatre vues actuelles. Le schéma KPM → XGBoost → TreeSHAP → état → recommandation → décision humaine possible relie les concepts du module au prototype.
- La discussion et la conclusion précisent les limites d’un test mono-UE et la portée du positionnement indicatif TRL 4. L’annexe donne la commande actuelle et identifie explicitement le mode de secours à six vues. Les références de la V3 sont conservées et le titre d’OpenRAN Gym ainsi que les liens ETSI des normes 3GPP ont été vérifiés.

## Interface et captures

Le point d’entrée courant est `app/ai_winet.py`. `app/streamlit_app.py` reste le point d’entrée de secours historique. Le chapitre 10 remplace les figures d’interface 10.1 à 10.8 de la V3 et actualise l’architecture, la navigation et les interactions. Le graphique scientifique de la figure 10.9 de la V3 provient de la phase 06 et figure désormais au chapitre du moteur de décision.

| Fonction | Capture du rapport |
| --- | --- |
| Identité, synthèse du test et activité UL | `overview-1920x1080.png` |
| Série KPM, période et indicateur | `analytics-1920x1080.png` |
| Comparaison de classification | `results-classification-1920x1080.png` |
| Prévisions de régression à la cible | `results-regression-1920x1080.png` |
| Alerte préventive et recommandation au rang 969 | `replay-969-1920x1080.png` |
| Explication locale du score au rang 969 | `treeshap-969-1920x1080.png`, détail agrandi |
| Forte utilisation au rang 973 | `replay-973-1920x1080.png`, détail agrandi |

Les 28 PNG proviennent de Chrome avec Streamlit lancé en local à 1920 × 1080 et 1366 × 768, à échelle 1. Ils comprennent également le mode relation PRB–débit, le classement TreeSHAP global, le replay en cours de lecture et les rangs 972, 974, 1006 et 1083. Les figures complètes retirent la marge vide sous l’interface. Les détails recadrés préservent leurs proportions. [Dossier des captures](figures/application/) · [Contrôle navigateur](controle/captures.json)

## Divergences et décisions de lecture

- Les six rangs demandés concordent avec les valeurs arrondies des exports de phases 04 et 06. Pour 969, le premier haut relevé arrive à 973, alors que la cible ponctuelle 974 vaut 7 078. Au rang 974, le retour à l’état normal prédit coïncide avec un nouvel épisode débutant au rang 977. Pour 1006, la fenêtre 1007–1011 culmine à 7 980 et le score 0,963 constitue une fausse alerte rétrospective.
- Results arrondit l’avance médiane de la tendance à 2 s dans l’interface. Le texte scientifique donne 1,5 s, arrondi de la valeur de phase 04 de 1,50008 s.
- La synthèse de phase 06 décrit le dernier rang d’alerte comme borne de clôture. Le code enregistre aussi `cloture_rang`, qui correspond au rang déclenchant la clôture. La V4 explicite les deux champs et conserve le bilan de 26 notifications.
- Le README amont du dataset décrit un volume sur plusieurs semaines. Le périmètre effectivement analysé est la feuille KPM locale de 1 138 mesures et 18 min 57 s. Les pertes, la gigue et la latence de bout en bout restent en dehors des mesures étudiées.

## Vérifications

- Les 29 tests existants ont réussi avec `python -B -m unittest discover -s tests -v`. Les 26 tests et 24 empreintes de la phase 08 sont des validations historiques. Les tests de l’interface à six vues couvrent le mode de secours. Le navigateur a également contrôlé le point d’entrée à quatre vues. [Journal des tests](controle/tests.log)
- Chrome a vérifié la concordance de l’historique, du rang, de la valeur actuelle, du point prévu, du score, de l’état et de l’inspection principale avec le journal de décision. Les contrôles des résultats retrouvent 21 épisodes sur 23, un gain de MAE de 55,9 % et 171 décisions pour 26 notifications. Les 470 empreintes du référentiel d’intégrité concordent avec l’état actuel. [Contrôle des exports](controle/science.json)
- La mise en page A4 emploie Latin Modern 11 points, la césure française, une numérotation principale qui commence à l’introduction, des en-têtes harmonisés et des tableaux décimaux. Les figures et tableaux ont des références croisées et des légendes numérotées, et le PDF comporte des signets et des liens internes. La planche porte les numéros physiques des pages. [Planche de contrôle](AI-WiNet_Rapport_V4_PLANCHE.pdf)
- Les **45 pages finales** ont été rendues en PNG et parcourues dans les six planches. Les figures de l’exploration et du moteur ont été regroupées pour résorber les pages de flottants isolés. Les recadrages de TreeSHAP et de la transition 973 ainsi que les tableaux de résultats ont été examinés à l’échelle de la page. Le journal final ne signale aucun débordement, caractère manquant ou renvoi non résolu. [PDF final](AI-WiNet_Rapport_V4.pdf)
- Le ZIP de 107 fichiers, avec `main.tex` à la racine et des chemins relatifs, a compilé en trois passes pdfLaTeX depuis une extraction temporaire. Le texte paginé de cette copie est identique à celui du PDF livré. [Projet LaTeX](AI-WiNet_Projet_LaTeX_V4.zip) · [Contrôle de livraison](controle/livraison.json)
