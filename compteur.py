"""Compte les images par seconde (touche F3 pour l'afficher)."""


class Compteur:
    def __init__(self):
        self.visible = False
        self.images = 0
        self.travail = 0.0        # temps passé à dessiner, en secondes
        self.debut = 0.0
        self.texte = "..."

    def ajouter(self, t, duree):
        """Une image de plus. Le texte est refait deux fois par seconde."""
        self.images += 1
        self.travail += duree
        passe = t - self.debut
        if passe >= 0.5:
            fps = self.images / passe
            ms = self.travail / self.images * 1000
            self.texte = f"{fps:.0f} images/s - {ms:.1f} ms par image"
            self.images, self.travail, self.debut = 0, 0.0, t
