"""Le dessin de l'œil, calculé avec numpy."""

import math

import numpy as np

from reglages import SHADES


class EyeShape:
    """Prépare la grille d'une fenêtre (calculée une seule fois)."""

    def __init__(self, cols, rows):
        self.cols, self.rows = cols, rows
        self.A = cols / (2 * rows)                      # largeur / hauteur réelle
        c = (np.arange(cols) + 0.5 - cols / 2) / (cols / 2) * self.A
        r = (np.arange(rows) + 0.5 - rows / 2) / (rows / 2)
        self.u, self.v = np.meshgrid(c, r)
        # Forme en amande de l'œil
        nu = self.u / (self.A * 0.95)
        self.lid = 0.62 * np.clip(1 - nu ** 2, 0, 1)    # demi-hauteur de l'ouverture
        self.inside = np.abs(self.v) < self.lid
        self.edge = np.abs(np.abs(self.v) - self.lid) < 0.06
        rng = np.random.default_rng(cols * rows)
        self.noise = rng.random((rows, cols))


def draw_eye(shape, look_x, look_y, slit, t, blink):
    """Calcule une image : renvoie (caractères, couleurs RGB)."""
    u, v, n = shape.u, shape.v, shape.noise

    # 1) La peau autour : rides sombres
    wrinkle = 0.5 + 0.5 * np.sin((np.abs(v) - shape.lid) * 30 + u * 3)
    lum = 0.15 + 0.25 * wrinkle * n
    rgb = np.stack([90 + 60 * wrinkle, 15 + 10 * wrinkle, 15 + 10 * wrinkle], axis=-1)

    # 2) Le blanc de l'œil (rougeâtre, avec des veines)
    veins = 0.5 + 0.5 * np.sin(np.arctan2(v, u) * 25 + n * 3)
    open_eye = shape.inside & (np.abs(v) < shape.lid * (1 - blink))
    lum = np.where(open_eye, 0.30 + 0.25 * n, lum)
    red_vein = veins > 0.85
    sclera = np.stack([150 + 70 * red_vein, 130 - 90 * red_vein, 130 - 90 * red_vein], axis=-1)
    rgb = np.where(open_eye[..., None], sclera, rgb)

    # 3) L'iris : il regarde vers la souris
    ix = look_x * shape.A * 0.45
    iy = look_y * 0.22
    R = 0.50
    d = np.sqrt((u - ix) ** 2 + (v - iy) ** 2)
    ang = np.arctan2(v - iy, u - ix)
    iris = open_eye & (d < R)
    streak = 0.5 + 0.5 * np.sin(ang * 45 + n * 2)
    ring = np.clip(1 - d / R, 0, 1)
    lum = np.where(iris, 0.55 + 0.45 * streak, lum)
    iris_rgb = np.stack([180 + 75 * streak, 20 + 30 * streak * ring, 25 + 15 * ring], axis=-1)
    rgb = np.where(iris[..., None], iris_rgb, rgb)

    # 4) La pupille : ronde, ou fente de prédateur
    if slit:
        half = 0.07 * np.sqrt(np.clip(1 - ((v - iy) / (R * 0.95)) ** 2, 0, 1))
        pupil = iris & (np.abs(u - ix) < half + 0.01)
    else:
        size = 0.17 + 0.02 * math.sin(t * 2)
        pupil = iris & (d < size)
    lum = np.where(pupil, 0.0, lum)
    rgb = np.where(pupil[..., None], np.array([10, 0, 0]), rgb)

    # 5) Reflets de lumière
    hl = open_eye & (np.sqrt((u - ix + 0.17) ** 2 + (v - iy + 0.17) ** 2) < 0.06)
    hl2 = open_eye & (np.sqrt((u - ix - 0.12) ** 2 + (v - iy - 0.12) ** 2) < 0.03)
    lum = np.where(hl | hl2, 1.0, lum)
    rgb = np.where((hl | hl2)[..., None], np.array([255, 235, 235]), rgb)

    # 6) Le bord des paupières
    lid_line = shape.edge & (np.abs(u) < shape.A * 0.95)
    lum = np.where(lid_line, 0.2, lum)
    rgb = np.where(lid_line[..., None], np.array([60, 5, 5]), rgb)

    level = np.clip((lum * (len(SHADES) - 1)).astype(int), 0, len(SHADES) - 1)
    chars = np.array(list(SHADES))[level]
    return chars, rgb
