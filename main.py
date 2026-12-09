import os

import matplotlib.pyplot as plt
import pandas as pd

# decription fichiers
REGION = "Nouvelle-Aquitaine"

FICH_RES = "data/fr-en-indicateurs-de-resultat-des-lycees-gt_v2.csv"
FICH_IPS = "data/fr-en-ips-lycees-ap2023.csv"

FIG_DIR = "figures"
OUT_CSV = "synthese.csv"

# Description Colonnes
COL_UAI = "uai"
COL_SECTEUR = "secteur"

COL_TAUX_MEN = "taux_men_total"
COL_VA_MEN = "va_men_total"
COL_IPS_GT = "ips_voie_gt"

COL_ANNEE = "annee"
COL_REN_TREE = "rentree_scolaire"

COL_REGION_RES = "libelle_region"  # résultats
COL_REGION_IPS = "region_academique"  # IPS

# mise en forme pour limiter le nombre de colonnes
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 2000)


# Fonctions
# affiche un titre bien visible dans la console.
def section(titre: str):
    """Séparateur pour que le fichier reste lisible."""
    print("\n" + "=" * 70)
    print(titre)
    print("=" * 70)


# lit le CSV en ettant des séparateurs ;
# et garde uai en texte pour éviter les soucis de format.
def load_csv(path: str) -> pd.DataFrame:
    """Lit un CSV séparé par ';' et garde uai en texte (zéros à gauche)."""
    return pd.read_csv(
        path,
        sep=";",
        dtype={COL_UAI: str},
        skipinitialspace=True,
    )


def to_num(s):
    """Convertit en nombre. Les valeurs impossibles deviennent NaN."""
    return pd.to_numeric(s, errors="coerce")


# Script principal
def main():
    os.makedirs(FIG_DIR, exist_ok=True)  # crée le dossier pour les figures

    section("1) Besoin & 2) Données (rappel)")
    print(f"Région : {REGION}")
    print("Question : les lycées privés font-ils mieux que les lycées publics ?")
    print("Indicateurs : taux de mentions, valeur ajoutée, et IPS (comparaison).")

    section("3) Extraction (lecture + filtres + jointure par UAI)")

    # charge les 2 fichiers CSV
    df_res = load_csv(FICH_RES)
    df_ips = load_csv(FICH_IPS)

    # Filtre les deux fichiers sur la région et les dates
    # (2024-2025 pour rentree scolaire et 2025 pour annee )
    df_res_f = df_res[
        (df_res[COL_REGION_RES].astype(str) == REGION)
        & (df_res[COL_ANNEE].astype(str) == "2025")
    ].copy()

    df_ips_f = df_ips[
        (df_ips[COL_REGION_IPS].astype(str) == REGION)
        & (df_ips[COL_REN_TREE].astype(str).str.contains("2024", na=False))
    ].copy()

    # Garder seulement les colonnes utiles avant jointure (plus rapide) et en fait une copie
    df_res_f = df_res_f[[COL_UAI, COL_SECTEUR, COL_TAUX_MEN, COL_VA_MEN]].copy()
    df_ips_f = df_ips_f[[COL_UAI, COL_SECTEUR, COL_IPS_GT]].copy()

    # Jointure INNER : on ne garde que les lycées présents dans les deux fichiers
    df = df_res_f.merge(
        df_ips_f,
        on=COL_UAI,
        how="inner",
        suffixes=("_res", "_ips"),
        validate="many_to_one",  # plus tolérant si un UAI apparaît plusieurs fois
    )

    # Secteur final pour sécuriser;
    # si secteur_res est vide (NaN), alors on prend secteur_ips”.sinon, on garde secteur_res.
    df["secteur_final"] = df["secteur_res"].fillna(df["secteur_ips"])
    df = df[df["secteur_final"].notna()].copy()

    # Ces lignes convertissent taux_men_total, va_men_total et ips_voie_gt en nombres
    # pour que les calculs et graphiques fonctionnent,
    # en mettant NaN quand la conversion est impossible
    section("4) Nettoyage (conversion numérique)")

    df[COL_TAUX_MEN] = to_num(df[COL_TAUX_MEN])
    df[COL_VA_MEN] = to_num(df[COL_VA_MEN])
    df[COL_IPS_GT] = to_num(df[COL_IPS_GT])

    # On ne garde que les lycées/secteurs où toutes les variables nécessaires aux calculs
    # (mentions, valeur ajoutée, IPS et secteur) sont bien renseignées,
    #  puis tu affiches combien il en reste.

    df_calc = df.dropna(
        subset=[COL_TAUX_MEN, COL_VA_MEN, COL_IPS_GT, "secteur_final"]
    ).copy()
    print(f"Lignes après jointure et nettoyage : {len(df_calc)}")

    # Calculs (par secteur + corrélation + tranches)
    section("5) Calculs")

    # résultats par secteur
    grp = (
        df_calc.groupby("secteur_final", dropna=False)
        .agg(
            nb_lycees=("uai", "nunique"),
            taux_men_moy=(COL_TAUX_MEN, "mean"),
            ips_moy=(COL_IPS_GT, "mean"),
            va_moy=(COL_VA_MEN, "mean"),
        )
        .reset_index()
    )

    grp["taux_men_moy"] = grp["taux_men_moy"].round(1)
    grp["ips_moy"] = grp["ips_moy"].round(2)
    grp["va_moy"] = grp["va_moy"].round(1)

    print("Résultats par secteur :")
    print(grp)

    # Export du dataframe en fichier CSV
    grp.to_csv(OUT_CSV, index=False, sep=";")
    print(f"Export : {OUT_CSV}")

    # Corrélation IPS vs taux mentions
    corr = df_calc[COL_IPS_GT].corr(df_calc[COL_TAUX_MEN], method="pearson")
    print(
        f"\nCorrélation Pearson IPS vs taux de mentions : {corr:.4f} (n={len(df_calc)})"
    )

    # calcul des tranches d’IPS (5 quantiles)
    dtmp = df_calc[["ips_voie_gt", "taux_men_total", "secteur_final", "uai"]].copy()
    dtmp["ips_tranche"] = pd.qcut(dtmp["ips_voie_gt"], q=5, duplicates="drop")

    tranches = (
        dtmp.groupby(["ips_tranche", "secteur_final"])
        .agg(
            n_lycees=("uai", "nunique"),
            taux_men_moy=("taux_men_total", "mean"),
        )
        .reset_index()
    )
    tranches["taux_men_moy"] = tranches["taux_men_moy"].round(1)

    section("Tranches d’IPS")
    print(tranches.head(15))

    # Visualisation
    section("6) Visualisation (2 figures)")

    # Figure 1 : nuage IPS vs taux mentions
    fig1_path = os.path.join(FIG_DIR, "nuage-ips-mentions.png")
    plt.figure(figsize=(8.5, 5.5))

    secteurs = sorted(df_calc["secteur_final"].unique())
    for sec in secteurs:
        dsec = df_calc[df_calc["secteur_final"] == sec]
        plt.scatter(
            dsec[COL_IPS_GT], dsec[COL_TAUX_MEN], alpha=0.7, s=28, label=str(sec)
        )

    plt.title(f"{REGION} : IPS vs taux de mentions (Bac GT 2025)")
    plt.xlabel("IPS voie générale & technologique")
    plt.ylabel("Taux de mentions (%)")
    plt.grid(True, alpha=0.3)
    plt.legend(title="Secteur")
    plt.tight_layout()
    plt.savefig(fig1_path, dpi=200)
    plt.close()
    print(f"Figure : {fig1_path}")

    # Figure 2 : tranches IPS (une courbe par secteur)
    fig2_path = os.path.join(FIG_DIR, "tranches-ips.png")
    plt.figure(figsize=(8.5, 5.5))

    # On ordonne les tranches par leur milieu (meilleure lecture)
    dtmp["ips_tranche"] = dtmp["ips_tranche"].cat.reorder_categories(
        dtmp["ips_tranche"].cat.categories, ordered=True
    )

    for sec in secteurs:
        tsec = tranches[tranches["secteur_final"] == sec].copy()
        # pour tracer en “x” : on utilise le rang de la tranche
        tsec = tsec.sort_values("ips_tranche")
        x = range(len(tsec))
        plt.plot(list(x), tsec["taux_men_moy"], marker="o", label=str(sec))

        # annotations n_lycees
        for i, n in enumerate(tsec["n_lycees"].tolist()):
            plt.text(i, tsec["taux_men_moy"].iloc[i], f" n={n}", fontsize=8)

    plt.title(f"{REGION} : taux de mentions par tranches d’IPS (Bac GT 2025)")
    plt.xlabel("Tranche d’IPS (de faible à forte)")
    plt.ylabel("Taux de mentions moyen (%)")
    plt.grid(True, alpha=0.3)
    plt.legend(title="Secteur")
    plt.tight_layout()
    plt.savefig(fig2_path, dpi=200)
    plt.close()
    print(f"Figure : {fig2_path}")

    # ============= 7) Restitution (phrase unique) =============
    section("7) Restitution (phrase unique)")

    # Pour rester simple : on compare juste les 2 secteurs les plus fréquents
    secteurs_pop = grp.sort_values("nb_lycees", ascending=False)[
        "secteur_final"
    ].tolist()
    s1 = secteurs_pop[0] if len(secteurs_pop) > 0 else None
    s2 = secteurs_pop[1] if len(secteurs_pop) > 1 else None

    if s1 and s2:
        row1 = grp[grp["secteur_final"] == s1].iloc[0]
        row2 = grp[grp["secteur_final"] == s2].iloc[0]

        population = df_calc["uai"].nunique()
        phrase = (
            f"Pour la session 2025 en {REGION} (population = {population} lycées GT à élèves comparables via IPS), "
            f"le taux de mentions moyen est de {row1['taux_men_moy']}% pour {s1} (IPS moyen = {row1['ips_moy']}) "
            f"contre {row2['taux_men_moy']}% pour {s2} (IPS moyen = {row2['ips_moy']}) ; "
            f"la valeur ajoutée moyenne est {row1['va_moy']} pour {s1} et {row2['va_moy']} pour {s2}."
        )
    else:
        population = df_calc["uai"].nunique()
        phrase = (
            f"Pour la session 2025 en {REGION} (population = {population} lycées GT à élèves comparables via IPS), "
            f"je n’ai pas assez de secteurs pour faire une comparaison complète privé/public."
        )

    print(phrase)
    section("Fin")

    print(len(grp))
