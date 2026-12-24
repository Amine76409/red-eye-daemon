"""Ce que tous les yeux partagent : l'heure, la souris, l'humeur."""

import math
import time


class Monde:
    def __init__(self):
        self.debut = time.perf_counter()
        self.t = 0.0              # temps écoulé, en secondes
        self.dt = 0.0             # temps depuis l'image d'avant
        self.souris = (0, 0)      # position de la souris sur l'écran
        self.vitesse = 0.0        # vitesse de la souris, en pixels par seconde
        self.immobile = 0.0       # temps depuis le dernier mouvement de la souris
        self.fin_bug = 0.0        # moment où l'image arrête de bugger
        self.colere = 0           # nombre de tentatives de fermeture
        self.slit = False         # mode prédateur

    def avancer(self):
        """Suit la vraie horloge : la vitesse est la même sur tous les PC."""
        t = time.perf_counter() - self.debut
        self.dt = min(t - self.t, 0.1)
        self.t = t

    def bouger_souris(self, position):
        """Note la nouvelle position de la souris."""
        if position == self.souris:
            self.immobile += self.dt
        else:
            self.immobile = 0.0
        chemin = math.dist(position, self.souris)
        self.vitesse += (chemin / max(self.dt, 0.001) - self.vitesse) * min(1, self.dt * 10)
        self.souris = position
