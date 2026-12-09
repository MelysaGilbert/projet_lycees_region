# Brief 6 bis — Les lycées d’une région : privés et publics (Nouvelle-Aquitaine)

## 1 Région choisie et question étudiée
Région choisie : Nouvelle-Aquitaine.

Question :
Dans la région Nouvelle-Aquitaine, les lycées privés font-ils mieux que les lycées publics ?

On compare des lycées à élèves comparables grâce à l’IPS (indice de position sociale).

## 2 Données utilisées (jeux, dates, liens)
Jeu 1 : résultats des lycées (Bac GT)
- Fichier : data/fr-en-indicateurs-de-resultat-des-lycees-gt_v2.csv
- Source : DEPP / data.education.gouv.fr
- Indicateurs utilisés :
  - uai (identifieant du lycée) 
  - taux_men_total (taux de mentions)
  - va_men_total (valeur ajoutée)
  - secteur (public / privé sous contrat)
- Lien (source) : data.education.gouv.fr (DEPP) / ensemble de données “résultats des lycées”

Jeu 2 : IPS des lycées
- Fichier attendu : data/fr-en-ips-lycees-ap2023.csv
- Source : DEPP / data.education.gouv.fr
- Indicateur utilisé :
  - uai (identifiant du lycée)  
  - ips_voie_gt
- Période : rentrée 2024-2025 (filtre via les valeurs contenant "2024" dans la colonne rentree_scolaire)
- Licence : Licence Ouverte 2.0
- Lien (source) : data.education.gouv.fr (DEPP) / ensemble de données “IPS lycées”

Dates de téléchargement :
- À compléter : indique la date (ou le mois/année) où tu as téléchargé chacun des deux fichiers.
- Exemple : Jeu 1 téléchargé en septembre 2025 ; Jeu 2 téléchargé en septembre 2025.

jointure et filtre : 
- Les deux jeux sont joints par code UAI.
- Le script ne garde que les lycées présents dans les deux jeux (jointure INNER).

## 3 Installation (sur Windows avec .venv)
Pré-requis : Python 3.x

1. Ouvrir PowerShell dans le dossier du projet
   - cd projet_lycees_region

2. Activer l’environnement virtuel
   - .\.venv\Scripts\Activate.ps1

3. Installer les dépendances
   - uv pip install -r requirements.txt
   (ou pip install -r requirements.txt si tu n’utilises pas uv)

## 4 Lancer le script
Dans PowerShell (dans le dossier du projet) :
- python main.py

- Le script lit les CSV présents dans data/
- Il génère :
  - synthese.csv
  - deux figures dans figures/
  - et une phrase de restitution affichée dans la console

## 5 Résultats par secteur
Le fichier : synthese.csv

Il contient une ligne par secteur (public / privé sous contrat), avec :
- nb_lycees (effectif de lycées après jointure)
- taux_men_moy (moyenne du taux de mentions)
- ips_moy (moyenne de l’IPS)
- va_men_moy (moyenne de la valeur ajoutée)

## 6 Deux figures produites
Le script génère automatiquement :

figures/nuage-ips-mentions.png
- Nuage de points : IPS vs taux de mentions
- Une couleur par secteur

figures/tranches-ips.png
- Taux de mentions moyen par tranche d’IPS
- Une courbe par secteur
- Les effectifs (n) sont affichés pour aider à interpréter

## 7 Phrase de restitution (dans la console)
Après le calcul, le script affiche une phrase unique indiquant notamment :
- la population (nombre de lycées après jointure),
- l’année (session 2025) et l’unité (taux de mentions),
- le taux de mentions moyen et l’IPS moyen,
- l’écart à IPS comparable (calculé à partir de tranches d’IPS communes),
- la valeur ajoutée moyenne,
- et un message si certains secteurs ont de petits effectifs.