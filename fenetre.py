"""Une fenêtre avec un œil dedans."""

import math
import random
import tkinter as tk

import numpy as np

from dessin import EyeShape, draw_eye
from reglages import BG, FONT


class EyeWindow:
    def __init__(self, app, win, cols, rows, title):
        self.app, self.win = app, win
        self.shape = EyeShape(cols, rows)
        win.title(title)
        win.configure(bg="#ff2020", padx=2, pady=2)      # bordure rouge
        self.text = tk.Text(win, width=cols, height=rows, bg=BG, font=FONT,
                            bd=0, highlightthickness=0, wrap="none", cursor="crosshair")
        self.text.pack(fill="both", expand=True)
        self.tags = set()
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

    def tag_for(self, r, g, b):
        name = "#%02x%02x%02x" % (r, g, b)
        if name not in self.tags:
            self.text.tag_configure(name, foreground=name)
            self.tags.add(name)
        return name

    def draw(self, t, slit):
        # Clignement des yeux de temps en temps
        if t > self.next_blink:
            self.blink = 1.0
            self.next_blink = t + random.uniform(3, 7)
        self.blink = max(0.0, self.blink - 0.25)

        dx, dy = self.look_at_mouse()
        chars, rgb = draw_eye(self.shape, dx, dy, slit, t, self.blink)
        q = (np.clip(rgb, 0, 255) // 24 * 24 + 12).clip(0, 255).astype(int)

        args = []
        for row in range(self.shape.rows):
            run, run_tag = "", None
            for col in range(self.shape.cols):
                tag = self.tag_for(*q[row, col])
                if tag != run_tag and run:
                    args += [run, run_tag]
                    run = ""
                run_tag = tag
                run += chars[row, col]
            args += [run + "\n", run_tag]
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", *args)
        self.text.config(state="disabled")
