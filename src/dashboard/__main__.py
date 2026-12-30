"""Point d'entrée de ``python -m dashboard``."""

import logging

from dashboard.app import create_app


def main() -> None:
    """Lance le serveur de développement Dash."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s — %(message)s")
    create_app().run(debug=True)


if __name__ == "__main__":
    main()

