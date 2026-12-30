"""Commande de reconstruction des CSV du projet."""

import argparse
import logging

from dashboard.data_pipeline.builder import (
    generer_tous_les_csv,
    obtenir_ou_preparer_prix_eur,
)
from dashboard.data_pipeline.exceptions import DataPreparationError


def construire_parseur() -> argparse.ArgumentParser:
    """Construit les options de la commande de préparation des données."""
    parseur = argparse.ArgumentParser(
        description="Télécharge et reconstruit les données du dashboard.",
    )
    parseur.add_argument(
        "--force",
        action="store_true",
        help="reconstruire les fichiers même s'ils sont déjà présents",
    )
    parseur.add_argument(
        "--minimal",
        action="store_true",
        help="produire uniquement les données nécessaires au dashboard",
    )
    parseur.add_argument(
        "--scenarios",
        type=int,
        default=None,
        help="nombre de scénarios par simulation complète",
    )
    return parseur


def main() -> int:
    """Exécute la préparation demandée et renvoie un code de sortie système."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s — %(message)s")
    arguments = construire_parseur().parse_args()
    try:
        if arguments.minimal:
            prix = obtenir_ou_preparer_prix_eur(force=arguments.force)
            print(
                f"Données du dashboard prêtes : {len(prix)} dates, "
                f"{len(prix.columns)} indices."
            )
        else:
            options = {"force": arguments.force}
            if arguments.scenarios is not None:
                options["n_scenarios"] = arguments.scenarios
            rapport = generer_tous_les_csv(**options)
            for fichier in rapport.fichiers:
                print(f"OK  {fichier}")
            print(f"Terminé en {rapport.duree_secondes:.2f} s.")
    except (DataPreparationError, ValueError) as erreur:
        logging.error("%s", erreur)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
