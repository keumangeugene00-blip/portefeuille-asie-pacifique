"""Exceptions propres à la préparation des données du dashboard."""


class DataPreparationError(RuntimeError):
    """Signale qu'un jeu de données exploitable n'a pas pu être construit."""

