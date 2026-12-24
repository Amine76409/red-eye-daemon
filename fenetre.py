"""Une fenêtre avec un œil dedans."""

import math
import random
import tkinter as tk

import numpy as np

from dessin import NB, PALETTE, EyeShape, draw_eye
from reglages import BG, FONT, SHADES

LETTRES = np.array(list(SHADES))


class EyeWindow:
    def __init__(self, app, win, cols, rows, title):
        self.app, self.win = app, win
        self.shape = EyeShape(cols, rows)
        win.title(title)
        win.configure(bg="#ff2020", padx=2, pady=2)      # bordure rouge
        self.text = tk.Text(win, width=cols, height=rows, bg=BG, font=FONT,
                            bd=0, highlightthickness=0, wrap="none", cursor="crosshair")
        self.text.pack(fill="both", expand=True)
        # Une étiquette par couleur de la palette, créée une seule fois
        for i, (r, g, b) in enumerate(PALETTE):
            self.text.tag_configure(f"c{i}", foreground=f"#{r:02x}{g:02x}{b:02x}")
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
        lettres = LETTRES[codes % NB]
        couleurs = codes // NB

        # On regroupe les cases voisines de la même couleur
        args = []
        for ligne, coul in zip(lettres, couleurs):
            coupes = np.flatnonzero(np.diff(coul)) + 1
            texte = "".join(ligne)
            debut = 0
            for fin in [*coupes.tolist(), len(texte)]:
                args += [texte[debut:fin], f"c{coul[debut]}"]
                debut = fin
            args += ["\n", ""]
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", *args)
        self.text.config(state="disabled")
