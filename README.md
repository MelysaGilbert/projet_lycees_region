# Brief 6 bis - Les lycées d'une région : privés et publics

## 1. Région choisie et question étudiée

**Région choisie : NOUVELLE-AQUITAINE**

### Question
Dans la région Nouvelle-Aquitaine, les lycées privés obtiennent-ils de meilleurs résultats que les lycées publics ?

Pour répondre à cette question, l'analyse compare :

- le taux de mentions au baccalauréat ;
- l'indice de position sociale (IPS) des élèves ;
- la valeur ajoutée des établissements ;
- les résultats à IPS comparable.

### Trois questions du besoin

**De quels lycées parle-t-on ?**

Les lycées généraux et technologiques de Nouvelle-Aquitaine présents dans les deux jeux de données.

**Mieux en quoi ?**

Par le taux de mentions obtenu au baccalauréat.

**À élèves comparables ?**

Oui, grâce à l'IPS (Indice de Position Sociale) et à l'analyse par tranches d'IPS.

---

## 2. Données utilisées

### Jeu 1 : Résultats des lycées GT

- **Fichier :** `data/fr-en-indicateurs-de-resultat-des-lycees-gt_v2.csv`
- **Source :** DEPP - data.education.gouv.fr
- **Session :** 2025
- **Licence :** Licence Ouverte 2.0

Colonnes utilisées :

- `uai`
- `secteur`
- `libelle_region`
- `taux_men_total`
- `va_men_total`

Lien :
https://data.education.gouv.fr

---

### Jeu 2 : IPS des lycées

- **Fichier :** `data/fr-en-ips-lycees-ap2023.csv`
- **Source :** DEPP - data.education.gouv.fr
- **Rentrée :** 2024-2025
- **Licence :** Licence Ouverte 2.0

Colonnes utilisées :

- `uai`
- `region_academique`
- `ips_voie_gt`

Lien :
https://data.education.gouv.fr


---

## 3. Préparation des données

### Filtrage

Le script conserve uniquement :

- les établissements de Nouvelle-Aquitaine ;
- la session 2025 pour les résultats ;
- la rentrée 2024-2025 pour l'IPS.

### Contrôle qualité

Le script affiche :

- le nombre de lycées avant la jointure ;
- le nombre de lycées après la jointure ;
- le nombre de valeurs manquantes pour chaque colonne utilisée.

### Jointure

Les deux jeux sont reliés grâce à la colonne :

```text
uai
```

Type de jointure :

```python
pd.merge(..., how="inner")
```

Seuls les lycées présents dans les deux fichiers sont conservés.

---

## 4. Installation

### Création de l'environnement virtuel

```powershell
uv venv
```

### Activation

```powershell
.\.venv\Scripts\Activate.ps1
```

### Installation des dépendances

```powershell
uv pip install -r requirements.txt
```

ou

```powershell
pip install -r requirements.txt
```

---

## 5. Lancement

Depuis le dossier du projet :

```powershell
uv run python main.py
```

Le script :

1. lit les fichiers du dossier `data/`
2. filtre les données
3. réalise la jointure
4. calcule les indicateurs
5. génère les graphiques
6. affiche les résultats dans la console

---

## 6. Résultats par secteur

Le script produit un tableau récapitulatif contenant, pour chaque secteur :

- l'effectif de lycées ;
- le taux moyen de mentions ;
- l'IPS moyen ;
- la valeur ajoutée moyenne.

Exemple :

| secteur | nb_lycees | mentions_moyennes | ips_moyen | va_moyenne |
|----------|----------:|------------------:|----------:|-----------:|
| Public | ... | ... | ... | ... |
| Privé sous contrat | ... | ... | ... | ... |

---

## 7. Corrélation IPS / taux de mentions

Le coefficient de corrélation de Pearson est calculé entre :

- `ips_voie_gt`
- `taux_men_total`

Ce calcul permet de mesurer le lien entre origine sociale moyenne des élèves et réussite au baccalauréat.

---

## 8. Figures produites

### 1. Nuage de points

Fichier :

```text
figures/nuage-ips-mentions.png
```

Contenu :

- IPS en abscisse ;
- taux de mentions en ordonnée ;
- une couleur par secteur.

Objectif :

Visualiser la relation entre IPS et réussite.

---

### 2. Analyse par tranches d'IPS

Fichier :

```text
figures/tranches-ips.png
```

Contenu :

- taux moyen de mentions ;
- tranches d'IPS ;
- distinction public / privé.

Objectif :

Comparer les deux secteurs à niveau social comparable.

---

## 9. Phrase de restitution

Le programme affiche une phrase de synthèse contenant :

- la région étudiée ;
- l'année analysée ;
- le nombre de lycées observés ;
- le taux moyen de mentions ;
- l'IPS moyen ;
- la valeur ajoutée moyenne ;
- l'écart observé entre public et privé à IPS comparable.

Exemple :

> En 2025, les lycées privés de Nouvelle-Aquitaine présentent un taux moyen de mentions de X %, pour un IPS moyen de Y, contre Z % dans le public. À IPS comparable, l'écart observé est de N points de pourcentage. La valeur ajoutée moyenne est de V points.

---

## 10. Arborescence du projet

```text
projet_lycees_region
├── .venv
├── data
│   ├── resultats-lycees.csv
│   └── ips-lycees.csv
├── figures
│   ├── nuage-ips-mentions.png
│   └── tranches-ips.png
├── .gitignore
├── main.py
├── README.md
└── requirements.txt
```

---

## 11. Dépôt GitHub

Le dépôt GitHub contient :

- `main.py`
- `README.md`
- `requirements.txt`
- `.gitignore`
- le dossier `figures`

Le dépôt **ne contient pas** :

- le dossier `data`
- le dossier `.venv`

---

## 12. Historique Git

Un commit est réalisé pour chaque étape importante :

1. création du projet ;
2. lecture des données ;
3. filtrage ;
4. jointure ;
5. calculs ;
6. graphiques ;
7. restitution ;
8. mise à jour du README.

Exemple :

```bash
git commit -m "Lecture et filtrage des données"
git commit -m "Ajout de la jointure des jeux"
git commit -m "Calcul des indicateurs par secteur"
git commit -m "Ajout des graphiques"
git commit -m "Ajout de la restitution finale"
```