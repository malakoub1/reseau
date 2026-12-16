# Système de design AI-WiNet

L’application utilise un espace blanc centré, une barre latérale repliable de 224 px et une typographie locale `Inter`, `Segoe UI` puis `system-ui`. Dans le logo, la courbe dessine le W de WiNet. Le point bleu au-delà de la courbe évoque la prévision ponctuelle. La composition complète apparaît dans la barre latérale, le signe seul dans Overview et dans l’onglet du navigateur.

| Logo | Fichier |
| --- | --- |
| Composition principale avec le nom vectorisé | [SVG](../../app/redesign/assets/logo.svg) · [PNG transparent, 1208 × 288](../../app/redesign/assets/logo.png) |
| Icône seule | [SVG](../../app/redesign/assets/mark.svg) · [PNG transparent, 256 × 256](../../app/redesign/assets/mark.png) |
| Favicon | [PNG, 32 × 32](../../app/redesign/assets/favicon.png) |

| Élément | Règle |
| --- | --- |
| Fonds | Blanc `#FFFFFF`, barre latérale `#F7F7F5`, détail `#FAFAFA` |
| Texte | Primaire `#171717`, secondaire `#383843`, discret `#61616A` |
| Identité | Indigo `#5B5BD6` pour le logo, l’action principale et le focus. Fond `#EDEEFF` pour le lien de navigation actif. |
| Données | Indigo `#5B5BD6` pour la série principale et XGBoost. Bleu `#3974C9` pour le point prévu en supervision et gris bleuté `#AAB8CC` pour la référence de classification. |
| États | Normal `#18734F`, vigilance `#915D08`, alerte `#AD452C`, forte utilisation `#A52F42`, indisponible `#61616A` |
| Typographie | Titres de page de 32 px, sections de 18 px, valeurs de 29 px, texte de 13 à 16 px |
| Espacement | Échelle de 4 à 40 px, commandes de 36 px, rayons usuels de 6 à 8 px |
| Graphiques | Fond blanc, grille fine, infobulles claires, zoom par sélection. Seuil relatif ocre `#936116` en trait discontinu, observation d’origine marquée par un point, prévision par un losange isolé. |
| Tableaux | Lignes horizontales, valeurs alignées à droite et états explicites pour les résultats absents. |
| Panneaux | Dialogue natif, fermeture par Échap, focus restitué à la commande d’ouverture. |

Les règles se trouvent dans [`workspace.css`](../../app/redesign/assets/workspace.css), [`chart_theme.json`](../../app/redesign/assets/chart_theme.json) et [`theme.py`](../../app/redesign/theme.py). La navigation et les sélecteurs de données utilisent Streamlit. Le composant de la supervision assemble l’état, la progression, les mesures, le graphique et les recommandations avant leur publication commune.

Le texte blanc du bouton principal présente un contraste de 5,37:1. Le lien actif associe le texte indigo foncé `#3F3FA7` à un fond indigo pâle pour un contraste de 7,37:1. Les états opérationnels conservent leurs libellés. La recommandation principale reçoit un filet indigo fin.

## Références publiques consultées

- ChatGPT pour la faible densité de l’accueil et les actions secondaires discrètes. [Interface publique](https://chatgpt.com/), [navigation de ChatGPT](https://help.openai.com/en/articles/10056348-finding-your-chats-projects-and-files-in-chatgpt)
- Notion pour l’organisation de l’espace de travail, le menu latéral et les niveaux de texte. [Menu latéral](https://www.notion.com/help/navigate-with-the-sidebar), [styles de page](https://www.notion.com/help/customize-and-style-your-content)
- Stripe pour l’alignement des valeurs, la composition des graphiques et la sobriété des tableaux. L’accès au tableau de bord a présenté un écran de connexion. [Guide du Dashboard](https://docs.stripe.com/dashboard/basics), [bibliothèque de composants](https://docs.stripe.com/stripe-apps/components)
- Linear pour les libellés courts et les détails accessibles depuis un historique compact, sur la base de la documentation publique. [Interface de la boîte de réception](https://linear.app/docs/inbox)
