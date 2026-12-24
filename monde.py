"""Ce que tous les yeux partagent : l'heure, la souris, l'humeur."""


class Monde:
    def __init__(self):
        self.t = 0.0              # temps écoulé, en secondes
        self.souris = (0, 0)      # position de la souris sur l'écran
        self.slit = False         # mode prédateur
