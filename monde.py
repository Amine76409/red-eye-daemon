"""Ce que tous les yeux partagent : l'heure, la souris, l'humeur."""

import time


class Monde:
    def __init__(self):
        self.debut = time.perf_counter()
        self.t = 0.0              # temps écoulé, en secondes
        self.dt = 0.0             # temps depuis l'image d'avant
        self.souris = (0, 0)      # position de la souris sur l'écran
        self.slit = False         # mode prédateur

    def avancer(self):
        """Suit la vraie horloge : la vitesse est la même sur tous les PC."""
        t = time.perf_counter() - self.debut
        self.dt = min(t - self.t, 0.1)
        self.t = t
