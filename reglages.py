"""Tous les réglages du programme, au même endroit."""

FPS = 60                  # images par seconde
TAILLE_LETTRE = 11        # hauteur des lettres de l'œil, en pixels
BLOC_LIGNES, BLOC_COLONNES = 8, 32   # taille d'un bloc d'image, en lettres
PRECISION = 120           # finesse du regard (plus petit = moins de calculs)
DUREE_BLINK = 0.28        # durée d'un clignement, en secondes
SOMMEIL = 20              # secondes sans bouger la souris avant de s'endormir
DUREE_BUG = 0.35          # durée du bug d'image quand on clique sur la croix
BG = "#050000"
MAX_EYES = 50             # nombre de petits yeux qui s'ouvrent quand on veut fermer
PETIT_OEIL = 44, 15       # taille d'un petit œil, en lettres
BUDGET = 0.012            # temps maximum pour dessiner à chaque image, en secondes
SHADES = " .:-=+*#%@"     # du plus sombre au plus clair
SECRET_CODE = "stop"      # mot de passe à taper pour tout fermer
