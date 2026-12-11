import matplotlib.pyplot as plt
import pandas as pd

# Lire les deux fichiers avec pd.read_csv, code uai en texte
resultats = pd.read_csv(
    "data/fr-en-indicateurs-de-resultat-des-lycees-gt_v2.csv",
    sep=";",
    dtype={"uai": str},
)

ips = pd.read_csv("data/fr-en-ips-lycees-ap2023.csv", sep=";", dtype={"uai": str})

# Région choisie
REGION = "NOUVELLE-AQUITAINE"

# # Selection des colonnes utiles
resultats = resultats[
    ["annee", "uai", "secteur", "libelle_region", "taux_men_total", "va_men_total"]
]

ips = ips[["rentree_scolaire", "uai", "region_academique", "ips_voie_gt"]]

# Filtrage region et année
resultats = resultats[
    (resultats["annee"] == 2025) & (resultats["libelle_region"] == REGION)
]

ips = ips[
    (ips["rentree_scolaire"] == "2024-2025") & (ips["region_academique"] == REGION)
]

# Compter valeurs manquantes
print("\nValeurs manquantes résultats :")
print(resultats.isna().sum())

print("\nValeurs manquantes IPS :")
print(ips.isna().sum())

# comptage nombre de lycées avant jointure
print("\nValeurs manquantes IPS :")
print(ips.isna().sum())

# Jointure des deux fichiers grâce à uai
lycees = pd.merge(resultats, ips, on="uai", how="inner")

# Comptage nombre lycée aprés jointure
print("Après jointure :", len(lycees))

# Résultats par secteur
resultats_secteur = (
    lycees.groupby("secteur")
    .agg(
        nb_lycees=("uai", "count"),
        mentions_moyennes=("taux_men_total", "mean"),
        ips_moyen=("ips_voie_gt", "mean"),
        va_moyenne=("va_men_total", "mean"),
    )
    .round(1)
)

print("\nRésultats par secteur")
print(resultats_secteur)

# Correlation IPS / mentions

correlation = lycees["ips_voie_gt"].corr(lycees["taux_men_total"])

print("\nCorrélation IPS / taux de mentions :", round(correlation, 3))

# Production graphiques

# Une couleur par secteur, la même dans les deux graphes
couleurs = {"public": "tab:blue", "privé sous contrat": "tab:orange"}

## Nuage de points : une couleur par secteur
for secteur in ["public", "privé sous contrat"]:
    groupe = lycees[lycees["secteur"] == secteur]
    plt.scatter(
        groupe["ips_voie_gt"],
        groupe["taux_men_total"],
        label=secteur,
        color=couleurs[secteur],
    )

plt.xlabel("IPS de la voie générale et technologique")
plt.ylabel("Taux de mentions, en %")
plt.title("IPS et taux de mentions des lycées")
plt.legend()
plt.savefig("figures/nuage-ips-mentions.png")
plt.show()

plt.figure(figsize=(8, 6))

for secteur in lycees["secteur"].unique():
    sous_table = lycees[lycees["secteur"] == secteur]

plt.scatter(sous_table["ips_voie_gt"], sous_table["taux_men_total"], label=secteur)
plt.title("IPS et taux de mentions en Nouvelle-Aquitaine")
plt.xlabel("IPS")
plt.ylabel("Taux de mentions (%)")
plt.legend()

plt.figtext(0.5, 0.01, "Source : DEPP", ha="center")

plt.savefig("figures/nuage-ips-mentions.png", bbox_inches="tight")

plt.close()

# Création des tranches d'IPS
bornes = [0, 110, 125, 140, 200]
noms = ["moins de 110", "110 à 125", "125 à 140", "plus de 140"]
lycees["tranche"] = pd.cut(lycees["ips_voie_gt"], bins=bornes, labels=noms)

# Calcul des moyennes
moyennes = lycees.groupby(["tranche", "secteur"], observed=False)[
    "taux_men_total"
].mean()
tableau = moyennes.unstack()
print(tableau.round(1))
print(lycees.groupby(["tranche", "secteur"], observed=False).size().unstack())

# graphique
tableau.plot(kind="bar", color=[couleurs[s] for s in tableau.columns])
plt.xlabel("Tranche d'IPS")
plt.ylabel("Taux de mentions moyen, en %")
plt.title("Taux de mentions moyen par tranche d'IPS")
plt.xticks(rotation=0)
plt.savefig("figures/tranches-ips.png")
plt.show()

ax = tableau.plot(kind="bar", color=[couleurs[s] for s in tableau.columns])

effectifs = lycees.groupby(["tranche", "secteur"], observed=False).size().unstack()

for conteneur, secteur in zip(ax.containers, tableau.columns):
    for barre, n in zip(conteneur, effectifs[secteur]):
        ax.annotate(
            f"n={int(n)}",
            (barre.get_x() + barre.get_width() / 2, barre.get_height()),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            fontsize=8,
        )

plt.xlabel("Tranche d'IPS")
plt.ylabel("Taux de mentions moyen, en %")
plt.title("Taux de mentions moyen par tranche d'IPS")
plt.xticks(rotation=0)
plt.savefig("figures/tranches-ips.png")
plt.show()

# Restitution
public = resultats_secteur.loc["public"]
prive = resultats_secteur.loc["privé sous contrat"]

ecart_mentions = prive["mentions_moyennes"] - public["mentions_moyennes"]

print(
    f"En 2025, en {REGION}, les lycées privés "
    f"({int(prive['nb_lycees'])} établissements) "
    f"présentent un taux moyen de mentions de "
    f"{prive['mentions_moyennes']} % pour un IPS moyen "
    f"de {prive['ips_moyen']}, contre "
    f"{public['mentions_moyennes']} % et un IPS moyen de "
    f"{public['ips_moyen']} dans le public ; "
    f"l'écart moyen observé est de "
    f"{round(ecart_mentions, 1)} points."
)
tableau.plot(kind="bar", color=[couleurs[s] for s in tableau.columns])

plt.xlabel("Tranche d'IPS")
plt.ylabel("Taux de mentions moyen, en %")
plt.title("Taux de mentions moyen par tranche d'IPS")
plt.xticks(rotation=0)
plt.savefig("figures/tranches-ips.png")
plt.show()

# Ajouter les effectifs dans le graphique (public)
############################################################

FONTSIZE_EFFECTIFS = 8
ECART_RECTANGLE_EFFECTIF = 2
COLOR_EFFECTIFS = "black"
DECALAGE_EFFECTIFS_PRIVES = 0.25


ips_moyens_publics = tableau["public"].tolist()
effectifs_public = (
    lycees.groupby(["tranche", "secteur"], observed=False)
    .size()
    .unstack()["public"]
    .tolist()
)

compteur = 0
for ips_moyen, effectif in zip(ips_moyens_publics, effectifs_public):
    plt.annotate(
        f"n={effectif}",
        (compteur, ips_moyen + ECART_RECTANGLE_EFFECTIF),
        fontsize=FONTSIZE_EFFECTIFS,
        color=COLOR_EFFECTIFS,
    )
    compteur += 1

############################################################
# Ajouter les effectifs dans le graphique (prive)
############################################################
ips_moyens_prives = tableau["privé sous contrat"].tolist()
effectifs_prives = (
    lycees.groupby(["tranche", "secteur"], observed=False)
    .size()
    .unstack()["privé sous contrat"]
    .tolist()
)

compteur = 0
for ips_moyen, effectif in zip(ips_moyens_prives, effectifs_prives):
    plt.annotate(
        f"n={effectif}",
        (compteur - DECALAGE_EFFECTIFS_PRIVES, ips_moyen + ECART_RECTANGLE_EFFECTIF),
        fontsize=FONTSIZE_EFFECTIFS,
        color=COLOR_EFFECTIFS,
    )
    compteur += 1


plt.xlabel("Tranche d'IPS")
plt.ylabel("Taux de mentions moyen, en %")
plt.title("Taux de mentions moyen par tranche d'IPS")
plt.xticks(rotation=0)
plt.savefig("figures/tranches-ips.png")
# plt.show()

print(tableau.round(1).fillna("Néant"))
