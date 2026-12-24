"""Le dessin de l'œil, calculé avec numpy.

Chaque case de l'image est un seul nombre, le "code" :
    code = numéro de couleur * nombre de caractères + numéro du caractère
C'est bien plus rapide que de garder 3 nombres (rouge, vert, bleu) par case.
"""

import numpy as np

from reglages import SHADES

NB = len(SHADES)

# ---------------- La palette ----------------
# Place de chaque matière dans la palette
PEAU, NB_PEAU = 0, 8
BLANC, VEINE = 8, 9
IRIS, NB_RAIE, NB_ANNEAU = 10, 8, 6
PUPILLE, REFLET, PAUPIERE = 58, 59, 60

NB_COLERE = 6      # du blanc calme au blanc plein de sang


def creer_palette():
    """Renvoie la liste de toutes les couleurs (rouge, vert, bleu)."""
    couleurs = []
    for i in range(NB_PEAU):
        w = i / (NB_PEAU - 1)
        couleurs.append((90 + 60 * w, 15 + 10 * w, 15 + 10 * w))
    couleurs.append((150, 130, 130))
    couleurs.append((220, 40, 40))
    for i in range(NB_RAIE):
        for j in range(NB_ANNEAU):
            s, r = i / (NB_RAIE - 1), j / (NB_ANNEAU - 1)
            couleurs.append((180 + 75 * s, 20 + 30 * s * r, 25 + 15 * r))
    couleurs += [(10, 0, 0), (255, 235, 235), (60, 5, 5)]
    return [tuple(int(c) for c in rgb) for rgb in couleurs]


PALETTE = creer_palette()


def coder(couleur, lum):
    """Mélange la couleur et la lumière (0 à 1) dans un seul nombre."""
    niveau = np.clip(np.asarray(lum) * (NB - 1), 0, NB - 1).astype(np.int16)
    return np.asarray(couleur, dtype=np.int16) * NB + niveau


# ---------------- La grille ----------------

class EyeShape:
    """Prépare la grille d'une fenêtre (calculée une seule fois)."""

    def __init__(self, cols, rows):
        self.cols, self.rows = cols, rows
        self.A = cols / (2 * rows)                      # largeur / hauteur réelle
        c = (np.arange(cols) + 0.5 - cols / 2) / (cols / 2) * self.A
        r = (np.arange(rows) + 0.5 - rows / 2) / (rows / 2)
        self.u, self.v = np.meshgrid(c.astype(np.float32), r.astype(np.float32))
        # Forme en amande de l'œil
        nu = self.u / (self.A * 0.95)
        self.lid = 0.62 * np.clip(1 - nu ** 2, 0, 1)    # demi-hauteur de l'ouverture
        self.edge = np.abs(np.abs(self.v) - self.lid) < 0.06
        rng = np.random.default_rng(cols * rows)
        self.noise = rng.random((rows, cols), dtype=np.float32)
        # La peau et le blanc de l'œil ne bougent jamais : on les garde
        self.peau, self.bord = dessiner_peau(self)
        self.blancs = [dessiner_blanc(self, i) for i in range(NB_COLERE)]

    def zone(self, x, y, rayon):
        """Le petit rectangle de cases qui contient un cercle."""
        def cases(centre, taille, largeur):
            debut = int((centre - rayon + largeur) / (2 * largeur) * taille)
            fin = int((centre + rayon + largeur) / (2 * largeur) * taille) + 1
            return slice(max(debut, 0), min(fin, taille))
        return cases(y, self.rows, 1), cases(x, self.cols, self.A)


# ---------------- Le dessin ----------------

R = 0.50      # rayon de l'iris


def dessiner_peau(shape):
    """La peau autour : rides sombres."""
    wrinkle = 0.5 + 0.5 * np.sin((np.abs(shape.v) - shape.lid) * 30 + shape.u * 3)
    couleur = PEAU + np.rint(wrinkle * (NB_PEAU - 1))
    codes = coder(couleur, 0.15 + 0.25 * wrinkle * shape.noise)
    # Le bord des paupières
    bord = shape.edge & (np.abs(shape.u) < shape.A * 0.95)
    codes[bord] = coder(PAUPIERE, 0.2)
    return codes, bord


def dessiner_blanc(shape, colere):
    """Le blanc de l'œil : plus il est en colère, plus il a de veines."""
    veins = 0.5 + 0.5 * np.sin(np.arctan2(shape.v, shape.u) * 25 + shape.noise * 3)
    couleur = np.where(veins > 0.85 - 0.17 * colere, VEINE, BLANC)
    return coder(couleur, 0.30 + 0.04 * colere + 0.25 * shape.noise)


def dessiner_iris(u, v, n, slit, pupille):
    """L'iris, la pupille et les reflets. u et v partent du centre de l'iris."""
    d = np.sqrt(u ** 2 + v ** 2)
    streak = 0.5 + 0.5 * np.sin(np.arctan2(v, u) * 45 + n * 2)
    ring = np.clip(1 - d / R, 0, 1)
    couleur = IRIS + np.rint(streak * (NB_RAIE - 1)) * NB_ANNEAU + np.rint(ring * (NB_ANNEAU - 1))
    codes = coder(couleur, 0.55 + 0.45 * streak)

    # La pupille : ronde, ou fente de prédateur
    if slit:
        half = 0.4 * pupille * np.sqrt(np.clip(1 - (v / (R * 0.95)) ** 2, 0, 1))
        pupil = np.abs(u) < half + 0.01
    else:
        pupil = d < pupille
    codes[pupil] = coder(PUPILLE, 0)

    # Reflets de lumière
    hl = (u + 0.17) ** 2 + (v + 0.17) ** 2 < 0.06 ** 2
    hl2 = (u - 0.12) ** 2 + (v - 0.12) ** 2 < 0.03 ** 2
    codes[hl | hl2] = coder(REFLET, 1)
    return codes, d < R


def bugger(codes, hasard):
    """Décale des lignes au hasard, comme une vieille télé cassée."""
    codes = codes.copy()
    for ligne in hasard.integers(0, len(codes), len(codes) // 3):
        codes[ligne] = np.roll(codes[ligne], hasard.integers(-12, 13))
    return codes


def draw_eye(shape, look_x, look_y, slit, pupille, blink, colere=0):
    """Calcule une image : renvoie un tableau de codes.

    pupille : rayon de la pupille.
    blink : 0 = œil ouvert, 1 = œil fermé.
    colere : 0 = calme, puis de plus en plus de veines.
    """
    # La paupière du haut descend beaucoup, celle du bas remonte un peu
    haut = shape.lid * (1.8 * blink - 1)
    bas = shape.lid * (1 - 0.2 * blink)
    ouvert = (shape.v > haut) & (shape.v < bas) & ~shape.bord
    codes = np.where(ouvert, shape.blancs[min(colere, NB_COLERE - 1)], shape.peau)

    # L'iris regarde vers la souris
    ix = look_x * shape.A * 0.45
    iy = look_y * 0.22
    zone = shape.zone(ix, iy, R)        # on ne calcule que cette partie
    iris, rond = dessiner_iris(shape.u[zone] - ix, shape.v[zone] - iy,
                               shape.noise[zone], slit, pupille)
    np.copyto(codes[zone], iris, where=ouvert[zone] & rond)

    # Le bord de la paupière descend avec elle
    if blink > 0.02:
        cils = (np.abs(shape.v - haut) < 0.05) & (np.abs(shape.v) < shape.lid)
        codes[cils] = coder(PAUPIERE, 0.45)
    return codes
