"""
Red Eye Daemon : un œil rouge en ASCII qui suit ta souris.

Essaie de fermer la fenêtre... il n'aime pas ça :
  - d'autres yeux apparaissent,
  - un faux message d'erreur s'affiche,
  - les pupilles deviennent des fentes de prédateur,
  - à la fin, il prend tout l'écran.

C'est une blague sans danger :
  >>> SEULE SORTIE : tape le mot de passe "stop" <<<
  (il n'y a volontairement plus de touche Échap)

Pour taper "stop" depuis n'importe où, installe la librairie keyboard :
  pip install keyboard
Sans elle, "stop" marche quand une fenêtre du programme est active,
et la touche Échap reste alors en secours pour ne jamais rester bloqué.

Sécurité : il y a un nombre maximum d'yeux (MAX_EYES), le PC ne gèle pas.

Lancer :  python eye_daemon.py
"""

import math
import os
import random
import tkinter as tk

import numpy as np

from dessin import EyeShape, draw_eye
from reglages import BG, FONT, FPS, MAX_EYES, SECRET_CODE

# On essaie d'importer la librairie "keyboard" (écoute le clavier partout).
# Si elle n'est pas installée, le mot de passe marche quand même, mais
# seulement quand une fenêtre du programme est active.
try:
    import keyboard
    HAS_KEYBOARD = True
except ImportError:
    HAS_KEYBOARD = False

# Couleurs pour le terminal (VS Code les affiche)
RED, YEL, GRY, RST = "\033[91m", "\033[93m", "\033[90m", "\033[0m"


def log(tag, msg, color=RED):
    print(f"{color}[{tag}]{RST} {msg}", flush=True)


# ---------------- Une fenêtre avec un œil ----------------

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


# ---------------- Le programme ----------------

class App:
    def __init__(self):
        self.root = tk.Tk()
        self.eyes = [EyeWindow(self, self.root, 110, 36, "eye_daemon.py — Red Eye Daemon")]
        self.anger = 0             # nombre de tentatives de fermeture
        self.slit = False          # mode prédateur
        self.final = False
        self.t = 0.0
        self.typed = ""          # ce que l'utilisateur tape (pour le mot de passe)
        self.global_typed = ""
        self.root.bind_all("<Key>", self.on_key)   # mot de passe (fenêtre active)

        # Sortie : le mot de passe "stop". Pas de touche Échap.
        if HAS_KEYBOARD:
            keyboard.on_press(self.on_global_key)   # "stop" marche partout
            log("STATUS", f"seule sortie : tape '{SECRET_CODE}' n'importe où", GRY)
        else:
            # keyboard absent : on garde Échap en SECOURS pour ne jamais rester bloqué
            self.root.bind_all("<Escape>", lambda e: self.quit())
            log("STATUS", f"tape '{SECRET_CODE}' (fenêtre active) — Échap en secours", GRY)

        log("DAEMON", f"Red-Eye-Daemon v1.0 — PID {os.getpid()}")
        log("STATUS", "watching cursor...", GRY)
        self.tick()
        self.root.mainloop()

    def on_key(self, event):
        """Mot de passe tapé quand une fenêtre du programme est active."""
        self.typed = (self.typed + event.char)[-len(SECRET_CODE):]
        if self.typed.lower() == SECRET_CODE:
            self.quit()

    def on_global_key(self, event):
        """Mot de passe tapé n'importe où sur le PC (librairie keyboard).
        Cette fonction tourne dans un autre thread : on renvoie l'arrêt
        vers tkinter avec after() pour que ce soit sans danger."""
        name = getattr(event, "name", "") or ""
        if len(name) == 1:
            self.global_typed = (self.global_typed + name)[-len(SECRET_CODE):]
            if self.global_typed.lower() == SECRET_CODE:
                self.root.after(0, self.quit)

    def quit(self):
        log("EXIT", "daemon stopped. bye.", GRY)
        if HAS_KEYBOARD:
            keyboard.unhook_all()      # on arrête d'écouter le clavier
        self.root.destroy()

    def cursor_near_close(self, eye):
        log("WARN", "cursor approaching [X] close button...", YEL)

    def close_attempt(self, eye):
        self.anger += 1
        log("ERROR", f"CLOSE_DENIED (tentative {self.anger}) — process cannot be terminated")
        if self.final:
            return
        # Plus tu insistes, plus il y a d'yeux
        for _ in range(min(self.anger, 3)):
            self.spawn_eye()
        if self.anger >= 3:
            self.show_error()
        if self.anger >= 5 and not self.slit:
            self.slit = True
            log("ALERT", "PREDATOR MODE ENGAGED")
        if self.anger >= 7:
            self.go_fullscreen()

    def spawn_eye(self, _double=True):
        if len(self.eyes) >= MAX_EYES + 1:
            return
        top = tk.Toplevel(self.root)
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        top.geometry(f"+{random.randint(0, max(sw - 450, 1))}+{random.randint(0, max(sh - 300, 1))}")
        name = random.choice(["EYE_01.EXE — WATCHING", "WATCHDOG.DLL", "SEE_YOU.EXE",
                              "DONT_LOOK_AWAY", "EYE_SPAWN // ACTIVE"])
        self.eyes.append(EyeWindow(self, top, 60, 20, name))
        log("SPAWN", f"new eye process: {name}")
        # Chaque œil qui s'ouvre en fait apparaître un autre (jusqu'au plafond MAX_EYES)
        if _double and len(self.eyes) < MAX_EYES + 1:
            self.root.after(120, lambda: self.spawn_eye(_double=True))

    def show_error(self):
        """Un faux message d'erreur (fermable, il ne fait rien de grave)."""
        box = tk.Toplevel(self.root)
        box.title("CRITICAL ERROR — eye_daemon.exe")
        box.configure(bg="#1a0000", padx=20, pady=15,
                      highlightbackground="#ff2020", highlightthickness=2)
        box.attributes("-topmost", True)
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        box.geometry(f"+{sw // 2 - 200}+{sh // 2 - 80}")
        tk.Label(box, text="⛔  CANNOT TERMINATE PROCESS", fg="#ff3030", bg="#1a0000",
                 font=("Consolas", 13, "bold")).pack(anchor="w")
        tk.Label(box, text="Error 0xDEAD: ACCESS_DENIED\nProcess eye_daemon refuses to close.\n",
                 fg="#ff9090", bg="#1a0000", font=("Consolas", 10), justify="left").pack(anchor="w")

        def ok():
            box.destroy()
            self.spawn_eye()

        tk.Button(box, text="OK", command=ok, bg="#ff2020", fg="white", width=10,
                  relief="flat").pack(side="right")
        box.protocol("WM_DELETE_WINDOW", ok)
        log("ERROR", "CRITICAL ERROR dialog shown")

    def go_fullscreen(self):
        """La fin : un œil géant qui prend tout l'écran."""
        self.final = True
        top = tk.Toplevel(self.root)
        top.attributes("-fullscreen", True)
        top.attributes("-topmost", True)
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        cols, rows = sw // 7, sh // 14          # taille approximative d'un caractère
        self.eyes.append(EyeWindow(self, top, cols, rows, "IT SEES YOU"))
        log("ALERT", "IT SEES YOU // IT SEES YOU // IT SEES YOU   (Échap = quitter)")

    def tick(self):
        for eye in list(self.eyes):
            try:
                # La grande fenêtre finale est rafraîchie moins souvent (elle est grosse)
                if eye.shape.cols > 150 and int(self.t * FPS) % 2:
                    continue
                eye.draw(self.t, self.slit)
            except tk.TclError:
                self.eyes.remove(eye)        # fenêtre déjà fermée
        self.t += 1 / FPS
        self.root.after(int(1000 / FPS), self.tick)


if __name__ == "__main__":
    App()
