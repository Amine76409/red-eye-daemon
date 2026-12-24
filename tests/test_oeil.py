"""Tests du dessin (pas besoin d'écran).  Lancer :  python -m unittest"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from compteur import Compteur
from dessin import IRIS, NB, PALETTE, PUPILLE, VEINE, EyeShape, bugger, draw_eye
from monde import Monde
from options import lire_options
from rendu import Lettres


def dessiner(shape, x=0, y=0, slit=False, pupille=0.17, blink=0, colere=0):
    return draw_eye(shape, x, y, slit, pupille, blink, colere)


class TestDessin(unittest.TestCase):
    def setUp(self):
        self.shape = EyeShape(110, 36)

    def test_taille_et_codes_valides(self):
        codes = dessiner(self.shape)
        self.assertEqual(codes.shape, (36, 110))
        self.assertGreaterEqual(codes.min(), 0)
        self.assertLess(codes.max(), len(PALETTE) * NB)

    def test_iris_suit_la_souris(self):
        def milieu(x):
            couleurs = dessiner(self.shape, x=x) // NB
            return np.nonzero(couleurs == PUPILLE)[1].mean()
        self.assertLess(milieu(-1), milieu(0))
        self.assertLess(milieu(0), milieu(1))

    def test_oeil_ferme(self):
        couleurs = dessiner(self.shape, blink=1) // NB
        self.assertFalse(((couleurs >= IRIS) & (couleurs <= PUPILLE)).any())

    def test_colere_ajoute_des_veines(self):
        def veines(colere):
            return (dessiner(self.shape, colere=colere) // NB == VEINE).sum()
        self.assertLess(veines(0), veines(3))
        self.assertEqual(veines(5), veines(50))     # pas de dépassement

    def test_dessin_ne_change_pas_la_grille(self):
        avant = self.shape.peau.copy()
        dessiner(self.shape, x=0.5, blink=0.5)
        self.assertTrue((self.shape.peau == avant).all())

    def test_toutes_les_directions(self):
        for cols, rows in [(10, 5), (60, 20), (274, 77)]:
            shape = EyeShape(cols, rows)
            for x in (-1.1, 0, 1.1):
                for y in (-1.1, 0, 1.1):
                    for slit in (True, False):
                        dessiner(shape, x, y, slit)

    def test_bug_garde_la_taille(self):
        codes = dessiner(self.shape)
        self.assertEqual(bugger(codes, np.random.default_rng(1)).shape, codes.shape)


class TestRendu(unittest.TestCase):
    def test_image(self):
        lettres = Lettres(11)
        codes = dessiner(EyeShape(60, 20))
        image = lettres.image(codes)
        self.assertEqual(image.size, (60 * lettres.larg, 20 * lettres.haut))

    def test_un_bloc_est_pareil_que_l_image_entiere(self):
        lettres = Lettres(11)
        codes = dessiner(EyeShape(60, 20))
        entiere = np.asarray(lettres.image(codes))
        bloc = np.asarray(lettres.image(codes[4:8, 10:20]))
        h, w = lettres.haut, lettres.larg
        self.assertTrue((entiere[4 * h:8 * h, 10 * w:20 * w] == bloc).all())


class TestReste(unittest.TestCase):
    def test_souris_immobile(self):
        monde = Monde()
        monde.dt = 0.5
        monde.bouger_souris((10, 10))
        monde.bouger_souris((10, 10))
        self.assertEqual(monde.immobile, 0.5)
        monde.bouger_souris((11, 10))
        self.assertEqual(monde.immobile, 0)

    def test_compteur(self):
        compteur = Compteur()
        for i in range(1, 32):
            compteur.ajouter(i / 60, 0.002)
        self.assertIn("60 images/s - 2.0 ms", compteur.texte)

    def test_options(self):
        self.assertEqual(lire_options(["--fps", "30"]).fps, 30)
        with self.assertRaises(SystemExit):
            lire_options(["--yeux", "5000"])


if __name__ == "__main__":
    unittest.main()
