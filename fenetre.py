"""Une fenêtre avec un œil dedans."""

import math
import random
import tkinter as tk

import numpy as np
from PIL import ImageTk

from dessin import EyeShape, draw_eye
from reglages import BANDE, BG
from rendu import Lettres


class EyeWindow:
    def __init__(self, app, win, cols, rows, title, lettres):
        self.app, self.win = app, win
        self.lettres = lettres                           # partagées entre tous les yeux
        self.shape = EyeShape(cols, rows)
        win.title(title)
        win.configure(bg="#ff2020", padx=2, pady=2)      # bordure rouge
        larg, haut = cols * lettres.larg, rows * lettres.haut
        self.toile = tk.Canvas(win, width=larg, height=haut, bg=BG,
                               bd=0, highlightthickness=0, cursor="crosshair")
        # L'image est coupée en bandes : on n'envoie à l'écran que celles qui changent
        self.bandes = []
        for debut in range(0, rows, BANDE):
            fin = min(debut + BANDE, rows)
            photo = ImageTk.PhotoImage("RGB", (larg, (fin - debut) * lettres.haut), master=win)
            self.toile.create_image(0, debut * lettres.haut, image=photo, anchor="nw")
            self.bandes.append((debut, fin, photo))
        self.avant = np.full((rows, cols), -1, dtype=np.int16)    # l'image d'avant
        self.toile.pack(fill="both", expand=True)
        self.blink = 0.0
        self.next_blink = random.uniform(2, 6)
        win.protocol("WM_DELETE_WINDOW", self.on_close)
        self.near_close = False

    def on_close(self):
        """On a cliqué sur la croix : il refuse de fermer."""
        self.app.close_attempt(self)

    def look_at_mouse(self):
        """Renvoie la direction de la souris (-1..1) par rapport au centre de la fenêtre."""
        w = self.win
        px, py = w.winfo_pointerx(), w.winfo_pointery()
        cx = w.winfo_rootx() + w.winfo_width() / 2
        cy = w.winfo_rooty() + w.winfo_height() / 2
        dx = (px - cx) / max(w.winfo_width(), 1) * 2
        dy = (py - cy) / max(w.winfo_height(), 1) * 2
        n = math.hypot(dx, dy)
        if n > 1:
            dx, dy = dx / n, dy / n
        # La souris s'approche de la croix (en haut à droite) ?
        right = w.winfo_rootx() + w.winfo_width()
        top = w.winfo_rooty()
        near = right - 60 < px < right + 5 and top - 40 < py < top + 5
        if near and not self.near_close:
            self.app.cursor_near_close(self)
        self.near_close = near
        return dx, dy

    def draw(self, t, slit):
        # Clignement des yeux de temps en temps
        if t > self.next_blink:
            self.blink = 1.0
            self.next_blink = t + random.uniform(3, 7)
        self.blink = max(0.0, self.blink - 0.25)

        dx, dy = self.look_at_mouse()
        codes = draw_eye(self.shape, dx, dy, slit, t, self.blink)
        self.afficher(codes)

    def afficher(self, codes):
        """Met à jour seulement les bandes qui ont changé."""
        change = (codes != self.avant).any(axis=1)
        for debut, fin, photo in self.bandes:
            if change[debut:fin].any():
                photo.paste(self.lettres.image(codes[debut:fin]))
        self.avant = codes
