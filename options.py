"""Les options qu'on peut écrire après le nom du programme."""

import argparse

from reglages import FPS, MAX_EYES, TAILLE_LETTRE


def entre(mini, maxi):
    """Vérifie qu'un nombre reste dans des limites raisonnables."""
    def verifier(texte):
        nombre = int(texte)
        if not mini <= nombre <= maxi:
            raise argparse.ArgumentTypeError(f"choisis un nombre entre {mini} et {maxi}")
        return nombre
    return verifier


def lire_options(arguments=None):
    p = argparse.ArgumentParser(description="Un œil rouge qui suit ta souris.")
    p.add_argument("--fps", type=entre(5, 144), default=FPS,
                   help=f"images par seconde (normal : {FPS})")
    p.add_argument("--yeux", type=entre(0, 50), default=MAX_EYES,
                   help=f"nombre de petits yeux qui s'ouvrent (normal : {MAX_EYES})")
    p.add_argument("--taille", type=entre(6, 30), default=TAILLE_LETTRE,
                   help=f"taille des lettres (normal : {TAILLE_LETTRE})")
    return p.parse_args(arguments)
