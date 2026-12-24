# VaR historique d'un portefeuille en Python

Objectif : répondre à la question « combien je peux perdre en 50 jours de bourse ? »

Tutoriel suivi : [Ryan O'Connell, Historical Method](https://ryanoconnellfinance.com/value-at-risk-historical-method/)

## Résultat

Avec 1 000 000 $ répartis à parts égales sur 5 ETF et 15 ans de données :

**VaR à 99 % sur 50 jours = environ 102 842 $**

Lecture : dans 99 % des cas, je ne perds pas plus de 102 842 $ en 50 jours.

Le chiffre change un peu à chaque lancement, car la période se termine toujours aujourd'hui.

## Les fichiers

| Fichier | Ce qu'il fait |
|---|---|
| `var_tutorial.py` | Le calcul pas à pas, avec mes commentaires et un graphique fixe |
| `dash_app.py` | Le même calcul dans une page web, avec des réglages |

## Lancer le code

```
python -m pip install yfinance pandas numpy matplotlib dash
```

Le graphique fixe :

```
python var_tutorial.py
```

La page interactive :

```
python dash_app.py
```

Puis ouvrir `http://127.0.0.1:8050` dans le navigateur. `Ctrl + C` dans le terminal pour arrêter.

Il faut Internet au lancement, pour télécharger les prix.

Utiliser `python` et pas `py` : sur mon PC, ce sont deux installations différentes.

## Le vocabulaire

| Mot | Ce que ça veut dire |
|---|---|
| Ticker | Code court d'un produit coté en bourse (SPY, GLD...) |
| ETF | Panier de titres qu'on achète comme une seule action |
| Portefeuille | L'ensemble de mes placements |
| Poids | La part de mon argent dans chaque produit. Je la choisis, et la somme fait 1 |
| Prix ajusté | Prix de clôture corrigé des dividendes, pour ne pas compter de fausses pertes |
| Rendement | De combien le prix a bougé. De 100 à 102 : +2 % |
| Log return | La même chose avec `ln(prix / prix de la veille)`. Il s'additionne d'un jour à l'autre |
| VaR | La perte que je ne dépasse que rarement |

Une VaR a toujours 3 éléments : **un montant, une durée, un niveau de confiance**.

## Les étapes

1. **Choisir la période.** Date de début = aujourd'hui moins 15 × 365 jours.
2. **Télécharger les prix ajustés.** Une colonne par ticker.
3. **Calculer les log returns.** Je compare chaque prix à celui de la veille. Le premier jour est vide, donc je le retire.
4. **Choisir les poids.** 5 produits, donc 20 % chacun.
5. **Calculer le rendement du portefeuille.** Un seul chiffre par jour.
6. **Passer à 50 jours.** J'additionne les rendements sur une fenêtre qui glisse : jours 1 à 50, puis 2 à 51, etc.
7. **Trouver la VaR.** Je range les résultats du pire au meilleur, je prends la limite des 1 % pires et je multiplie par 1 000 000 $.

## Le point à ne pas oublier

- **Entre les jours**, j'additionne les log returns.
- **Entre les produits**, je fais la moyenne des rendements en %.

D'où l'aller-retour dans le code :

log returns > `expm1` > rendements en % > `dot(weights)` > portefeuille en % > `log1p` > log return du portefeuille

`expm1` repasse en %, `log1p` repasse en log.

## Lire le graphique

![figure](./DISTRIBUTION_OF_PORTFOLIO_DAY_RETURNS_VaR.png)

- À gauche de 0, des pertes. À droite, des gains.
- Plus une barre est haute, plus ce résultat est fréquent.
- La ligne rouge est la VaR : seulement 1 % des résultats sont à sa gauche.

## La page Dash

![figure_dash](./dash_app_capture.png)

Dash permet de créer une page web en Python. Je peux changer deux réglages, et la VaR se recalcule tout de suite :

- **la durée**, de 1 à 50 jours ;
- **le niveau de confiance**, 95 % ou 99 %.

Comment le fichier est organisé :

| Partie | Son rôle |
|---|---|
| `charger_rendements` | Télécharge les prix et calcule le rendement du portefeuille. Lent, donc fait une seule fois au démarrage |
| `calculer_var` | Calcule les résultats en dollars et la VaR. Rapide, donc refait à chaque réglage |
| `app.layout` | Ce qu'on voit : titre, réglages, phrase, graphique |
| `mettre_a_jour` | Le callback : la fonction que Dash relance quand je touche un réglage |

Dans le callback, `Input` est ce qui déclenche le calcul, `Output` est l'endroit où va le résultat.

Ce que j'observe en jouant avec les réglages :

- à 95 %, la VaR baisse, car j'accepte de me tromper plus souvent ;
- sur 1 jour, elle baisse aussi, car on perd en général moins en un jour qu'en 50.

## Les limites

- **La VaR ne dit pas combien je perds au-delà.** Elle montre où commence la zone dangereuse, pas où elle s'arrête. C'est pour ça qu'on fait aussi des stress tests.
- **Elle suppose que l'avenir ressemble au passé.**
- **Sur 50 jours, elle est moins fiable.** Les fenêtres se chevauchent, donc une seule mauvaise journée est comptée 50 fois.
- **Les frais ne sont pas comptés**, alors que garder 20 % partout oblige à acheter et vendre chaque jour.

## Ce que j'envisage

- Tester d'autres poids, par exemple 80 % sur QQQ, et ajouter ce réglage à la page
- Refaire l'exercice sur le prix du gaz (`TTF=F`), sur 1 jour
- Tester la VaR : compter les jours où la perte réelle l'a dépassée