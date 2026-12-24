"""Une fenêtre avec un œil dedans."""

import math
import random
import tkinter as tk
from functools import lru_cache

import numpy as np
from PIL import ImageTk

from dessin import EyeShape, bugger, draw_eye
from reglages import BG, BLOC_COLONNES, BLOC_LIGNES, DUREE_BLINK, PRECISION, SOMMEIL

HASARD = np.random.default_rng()


@lru_cache(maxsize=4)
def grille(cols, rows):
    """Les yeux de même taille partagent la même grille."""
    return EyeShape(cols, rows)


class EyeWindow:
    def __init__(self, app, win, cols, rows, title, lettres):
        self.app, self.win = app, win
        self.lettres = lettres                           # partagées entre tous les yeux
        self.shape = grille(cols, rows)
        win.title(title)
        win.configure(bg="#ff2020", padx=2, pady=2)      # bordure rouge
        larg, haut = cols * lettres.larg, rows * lettres.haut
        self.toile = tk.Canvas(win, width=larg, height=haut, bg=BG,
                               bd=0, highlightthickness=0, cursor="crosshair")
        # L'image est coupée en blocs : on n'envoie à l'écran que ceux qui changent
        self.blocs = []
        for y in range(0, rows, BLOC_LIGNES):
            for x in range(0, cols, BLOC_COLONNES):
                zone = slice(y, min(y + BLOC_LIGNES, rows)), slice(x, min(x + BLOC_COLONNES, cols))
                taille = ((zone[1].stop - x) * lettres.larg, (zone[0].stop - y) * lettres.haut)
                photo = ImageTk.PhotoImage("RGB", taille, master=win)
                self.toile.create_image(x * lettres.larg, y * lettres.haut, image=photo, anchor="nw")
                self.blocs.append((zone, photo))
        self.avant = np.full((rows, cols), -1, dtype=np.int16)    # l'image d'avant
        self.info = self.toile.create_text(8, 6, anchor="nw", fill="#ffb0b0",
                                           font=("Consolas", 11, "bold"))
        self.info_texte = ""
        self.toile.pack(fill="both", expand=True)
        self.blink = 0.0                                 # 0 = ouvert, 1 = fermé
        self.debut_blink = -9.0
        self.next_blink = random.uniform(2, 6)
        win.protocol("WM_DELETE_WINDOW", self.on_close)
        self.near_close = False
        self.pupille = 0.17
        self.sommeil = 0.0
        # Le regard glisse vers la souris au lieu de sauter dessus
        self.regard_x = self.regard_y = 0.0
        self.vivacite = random.uniform(9, 16)            # chaque œil a son caractère
        self.ecart = (0.0, 0.0)
        self.prochain_ecart = 0.0
        self.position = None
        self.etat = None
        self.dt = self.dernier = 0.0
        win.bind("<Configure>", self.oublier_position)

    def on_close(self):
        """On a cliqué sur la croix : il refuse de fermer."""
        self.app.close_attempt(self)

    def ecrire(self, texte):
        """Écrit un petit texte en haut à gauche de l'œil."""
        if texte != self.info_texte:
            self.toile.itemconfigure(self.info, text=texte)
            self.info_texte = texte

    def oublier_position(self, event):
        """La fenêtre a bougé : il faudra relire sa position."""
        self.position = None

    def lire_position(self):
        """Position de la fenêtre, relue seulement si elle a bougé."""
        if self.position is None:
            w = self.win
            self.position = (w.winfo_rootx(), w.winfo_rooty(),
                             max(w.winfo_width(), 1), max(w.winfo_height(), 1))
        return self.position

    def look_at_mouse(self, souris):
        """Renvoie la direction de la souris (-1..1) par rapport au centre de la fenêtre."""
        px, py = souris
        x, y, larg, haut = self.lire_position()
        dx = (px - x - larg / 2) / larg * 2
        dy = (py - y - haut / 2) / haut * 2
        n = math.hypot(dx, dy)
        if n > 1:
            dx, dy = dx / n, dy / n
        # La souris s'approche de la croix (en haut à droite) ?
        near = x + larg - 60 < px < x + larg + 5 and y - 40 < py < y + 5
        if near and not self.near_close:
            self.app.cursor_near_close(self)
        self.near_close = near
        return dx, dy

    def bouger_regard(self, monde):
        """Fait glisser l'œil vers la souris, avec de petits tremblements."""
        dx, dy = self.look_at_mouse(monde.souris)
        # Souris immobile : l'œil fait de petits mouvements, comme un vrai
        if monde.immobile > 1 and monde.t > self.prochain_ecart:
            self.ecart = (random.uniform(-0.06, 0.06), random.uniform(-0.06, 0.06))
            self.prochain_ecart = monde.t + random.uniform(0.4, 2.0)
        elif monde.immobile == 0:
            self.ecart = (0.0, 0.0)
        part = 1 - math.exp(-self.dt * self.vivacite)
        self.regard_x += (dx + self.ecart[0] - self.regard_x) * part
        self.regard_y += (dy + self.ecart[1] - self.regard_y) * part
        return self.regard_x, self.regard_y

    def bouger_pupille(self, monde):
        """La pupille s'ouvre quand la souris est proche, se serre quand elle va vite."""
        px, py = monde.souris
        x, y, larg, haut = self.lire_position()
        distance = math.hypot(px - x - larg / 2, py - y - haut / 2) / larg
        but = 0.17 + 0.07 * max(0, 1 - distance) - 0.07 * min(1, monde.vitesse / 3000)
        self.pupille += (but - self.pupille) * (1 - math.exp(-self.dt * 6))
        return self.pupille + 0.012 * math.sin(monde.t * 2)      # elle respire

    def draw(self, monde):
        """Dessine l'œil. Renvoie False s'il n'y avait rien à changer."""
        t = monde.t
        self.dt = min(t - self.dernier, 0.2)     # temps depuis SON dernier dessin
        self.dernier = t
        # Clignement des yeux de temps en temps
        if t > self.next_blink:
            self.debut_blink = t
            # Une fois sur cinq, il cligne deux fois de suite
            attente = 0.35 if random.random() < 0.2 else random.uniform(3, 7)
            self.next_blink = t + attente
        avance = (t - self.debut_blink) / DUREE_BLINK
        self.blink = math.sin(math.pi * avance) if avance < 1 else 0.0
        # Plus rien ne bouge : il s'endort doucement, et se réveille d'un coup
        but = 0.8 if monde.immobile > SOMMEIL else 0.0
        self.sommeil += (but - self.sommeil) * (1 - math.exp(-self.dt * (12 if but == 0 else 0.5)))
        self.blink = max(self.blink, self.sommeil)

        dx, dy = self.bouger_regard(monde)
        pupille = self.bouger_pupille(monde)

        # Rien n'a bougé depuis l'image d'avant ? On ne recalcule rien.
        etat = (round(dx * PRECISION), round(dy * PRECISION), round(self.blink * 40),
                round(pupille * 250), monde.slit, monde.colere)
        bug = t < monde.fin_bug
        if etat == self.etat and not bug:
            return False
        self.etat = None if bug else etat      # après un bug, on redessine tout propre
        codes = draw_eye(self.shape, dx, dy, monde.slit, pupille, self.blink,
                         monde.colere)
        self.afficher(bugger(codes, HASARD) if bug else codes)
        return True

    def afficher(self, codes):
        """Met à jour seulement les blocs qui ont changé."""
        change = codes != self.avant
        for zone, photo in self.blocs:
            if change[zone].any():
                photo.paste(self.lettres.image(codes[zone]))
        self.avant = codes
