"""
Mesure la vitesse de l'œil : combien de temps pour une image ?

Lancer :  python mesure.py
"""

import time
import tkinter as tk

from fenetre import EyeWindow
from rendu import Lettres

IMAGES = 40


class FausseApp:
    """Remplace le vrai programme pendant la mesure."""

    def close_attempt(self, eye):
        pass

    def cursor_near_close(self, eye):
        pass


def mesurer(root, lettres, nom, cols, rows):
    win = tk.Toplevel(root)
    eye = EyeWindow(FausseApp(), win, cols, rows, nom, lettres)
    eye.next_blink = 9999
    # On fait bouger le regard en rond : c'est le cas le plus lent
    eye.draw(0, False)
    win.update()
    debut = time.perf_counter()
    for i in range(IMAGES):
        win.geometry(f"+{i % 20}+0")
        eye.draw(i / 15, i % 2 == 0)
        win.update()
    ms = (time.perf_counter() - debut) / IMAGES * 1000
    print(f"{nom:<14} {cols:>3} x {rows:<3} {ms:7.1f} ms par image  ({1000 / ms:5.0f} images/s)")
    win.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    lettres = Lettres()
    mesurer(root, lettres, "petit œil", 60, 20)
    mesurer(root, lettres, "œil normal", 110, 36)
    mesurer(root, lettres, "plein écran", 274, 77)
    root.destroy()
