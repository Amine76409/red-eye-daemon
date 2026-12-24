"""Transforme les codes de l'œil en vraie image.

Astuce : on dessine UNE fois chaque lettre dans chaque couleur, au démarrage.
Ensuite, faire une image, c'est juste recopier des petits morceaux tout prêts.
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from dessin import PALETTE
from reglages import BG, SHADES, TAILLE_LETTRE

# On prend la première police trouvée (Windows, puis Linux, puis Mac)
POLICES = ["consola.ttf", "DejaVuSansMono.ttf", "Menlo.ttc", "cour.ttf"]


def charger_police(taille):
    for nom in POLICES:
        try:
            return ImageFont.truetype(nom, taille)
        except OSError:
            continue
    return ImageFont.load_default()


class Lettres:
    """Toutes les lettres, déjà dessinées dans toutes les couleurs."""

    def __init__(self, taille=TAILLE_LETTRE):
        police = charger_police(taille)
        haut, bas = police.getmetrics() if hasattr(police, "getmetrics") else (9, 2)
        self.larg = max(1, round(police.getlength("@")))
        self.haut = haut + bas

        # 1) La forme de chaque lettre (0 = fond, 1 = lettre)
        formes = []
        for lettre in SHADES:
            img = Image.new("L", (self.larg, self.haut))
            ImageDraw.Draw(img).text((0, 0), lettre, fill=255, font=police)
            formes.append(np.asarray(img, dtype=np.float32) / 255)
        formes = np.stack(formes)[None, ..., None]

        # 2) On la peint avec chaque couleur de la palette
        fond = np.array([int(BG[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)
        couleurs = np.array(PALETTE, dtype=np.float32)[:, None, None, None, :]
        pixels = (fond + (couleurs - fond) * formes).astype(np.uint8)

        # 3) Une ligne de pixels d'une lettre = un seul gros élément à recopier
        pixels = np.ascontiguousarray(pixels.reshape(-1, self.larg * 3))
        self.morceaux = pixels.view(f"V{self.larg * 3}").ravel()
        self.numeros = np.arange(self.haut, dtype=np.int32)[None, :, None]

    def image(self, codes):
        """Transforme un tableau de codes en image."""
        rows, cols = codes.shape
        places = codes[:, None, :].astype(np.int32) * self.haut + self.numeros
        pixels = np.take(self.morceaux, places)
        taille = (cols * self.larg, rows * self.haut)
        return Image.frombuffer("RGB", taille, pixels.tobytes(), "raw", "RGB", 0, 1)
