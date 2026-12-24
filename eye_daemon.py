"""
Red Eye Daemon : un œil rouge en ASCII qui suit ta souris.

Essaie de fermer la fenêtre... il n'aime pas ça :
  - 50 autres yeux apparaissent,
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

Sécurité : il y a un nombre maximum d'yeux, le PC ne gèle pas.

Lancer :  python eye_daemon.py
Options : python eye_daemon.py --help
"""

import ctypes
import os
import random
import time
import tkinter as tk

from compteur import Compteur
from fenetre import EyeWindow
from monde import Monde
from options import lire_options
from reglages import BUDGET, DUREE_BUG, PETIT_OEIL, SECRET_CODE, SOMMEIL
from rendu import Lettres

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


def image_nette():
    """Windows agrandit (et rend flou) les vieux programmes : on lui dit non."""
    if os.name == "nt":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass                    # vieux Windows : tant pis, ça marche quand même


# ---------------- Le programme ----------------

class App:
    def __init__(self, options):
        self.options = options
        image_nette()
        self.root = tk.Tk()
        self.monde = Monde()
        # Sur un écran zoomé (125 %, 150 %...), les lettres grandissent aussi
        zoom = self.root.winfo_fpixels("1i") / 96
        self.lettres = Lettres(max(6, round(options.taille * zoom)))
        self.eyes = [EyeWindow(self, self.root, 110, 36, "eye_daemon.py — Red Eye Daemon",
                               self.lettres)]
        self.final = False
        self.arrivee = False       # True = des yeux sont en train de s'ouvrir
        self.tour = 0              # le prochain œil à dessiner
        self.typed = ""          # ce que l'utilisateur tape (pour le mot de passe)
        self.global_typed = ""
        self.stop = False        # True = il faut tout fermer
        self.compteur = Compteur()
        self.root.bind_all("<F3>", self.on_f3)     # affiche la vitesse
        self.root.bind_all("<Key>", self.on_key)   # mot de passe (fenêtre active)

        # Sortie : le mot de passe "stop". Pas de touche Échap.
        if HAS_KEYBOARD:
            keyboard.on_press(self.on_global_key)   # "stop" marche partout
            log("STATUS", f"seule sortie : tape '{SECRET_CODE}' n'importe où", GRY)
        else:
            # keyboard absent : on garde Échap en SECOURS pour ne jamais rester bloqué
            self.root.bind_all("<Escape>", self.on_escape)
            log("STATUS", f"tape '{SECRET_CODE}' (fenêtre active) — Échap en secours", GRY)

        log("DAEMON", f"Red-Eye-Daemon v1.0 — PID {os.getpid()}")
        log("STATUS", "watching cursor...", GRY)
        self.tick()
        self.root.mainloop()

    def on_f3(self, event):
        self.compteur.visible = not self.compteur.visible

    def on_escape(self, event):
        self.stop = True

    def on_key(self, event):
        """Mot de passe tapé quand une fenêtre du programme est active."""
        self.typed = (self.typed + event.char)[-len(SECRET_CODE):]
        if self.typed.lower() == SECRET_CODE:
            self.stop = True

    def on_global_key(self, event):
        """Mot de passe tapé n'importe où sur le PC (librairie keyboard).
        Cette fonction tourne dans un autre thread : elle ne touche pas à
        tkinter, elle lève juste un drapeau."""
        name = getattr(event, "name", "") or ""
        if len(name) == 1:
            self.global_typed = (self.global_typed + name)[-len(SECRET_CODE):]
            if self.global_typed.lower() == SECRET_CODE:
                self.stop = True           # lu par tick(), dans le bon thread

    def quit(self):
        log("EXIT", "daemon stopped. bye.", GRY)
        if HAS_KEYBOARD:
            keyboard.unhook_all()      # on arrête d'écouter le clavier
        self.root.destroy()

    def cursor_near_close(self, eye):
        log("WARN", "cursor approaching [X] close button...", YEL)

    def close_attempt(self, eye):
        self.monde.colere += 1
        self.monde.fin_bug = self.monde.t + DUREE_BUG
        log("ERROR", f"CLOSE_DENIED (tentative {self.monde.colere}) — process cannot be terminated")
        if self.final:
            return
        # Il voulait fermer ? Tous les autres yeux arrivent
        self.appeler_les_yeux()
        if self.monde.colere >= 3:
            self.show_error()
        if self.monde.colere >= 5 and not self.monde.slit:
            self.monde.slit = True
            log("ALERT", "PREDATOR MODE ENGAGED")
        if self.monde.colere >= 7:
            self.go_fullscreen()

    def appeler_les_yeux(self):
        """Ouvre les petits yeux un par un, très vite, jusqu'au maximum."""
        if not self.arrivee and len(self.eyes) <= self.options.yeux:
            self.arrivee = True
            log("ALERT", f"calling {self.options.yeux} eyes...")
            self.spawn_eye()

    def spawn_eye(self):
        if self.final or self.stop or len(self.eyes) > self.options.yeux:
            self.arrivee = False
            return
        top = tk.Toplevel(self.root)
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        cols, rows = PETIT_OEIL
        larg, haut = cols * self.lettres.larg + 30, rows * self.lettres.haut + 60
        top.geometry(f"+{random.randint(0, max(sw - larg, 1))}+{random.randint(0, max(sh - haut, 1))}")
        name = random.choice(["EYE_01.EXE — WATCHING", "WATCHDOG.DLL", "SEE_YOU.EXE",
                              "DONT_LOOK_AWAY", "EYE_SPAWN // ACTIVE"])
        self.eyes.append(EyeWindow(self, top, cols, rows, name, self.lettres))
        log("SPAWN", f"eye {len(self.eyes) - 1}/{self.options.yeux}: {name}")
        self.root.after(25, self.spawn_eye)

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
            self.appeler_les_yeux()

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
        # Juste assez de lettres pour remplir l'écran
        cols, rows = sw // self.lettres.larg + 1, sh // self.lettres.haut + 1
        self.eyes.append(EyeWindow(self, top, cols, rows, "IT SEES YOU", self.lettres))
        log("ALERT", "IT SEES YOU // IT SEES YOU // IT SEES YOU")
        log("STATUS", f"pour sortir : tape '{SECRET_CODE}'", GRY)
        top.focus_force()        # pour que le mot de passe marche tout de suite

    def tick(self):
        if self.stop:
            self.quit()
            return
        debut = time.perf_counter()
        self.monde.avancer()
        # La souris est lue une seule fois pour tous les yeux
        dormait = self.monde.immobile > SOMMEIL
        self.monde.bouger_souris(self.root.winfo_pointerxy())
        dort = self.monde.immobile > SOMMEIL
        if dort != dormait:
            log("STATUS", "falling asleep..." if dort else "I SEE YOU MOVING", GRY if dort else RED)
        # En plein écran, on ne voit que le dernier œil : inutile de dessiner les autres
        yeux = self.eyes[-1:] if self.final else self.eyes
        # Avec 50 yeux, on dessine chacun son tour, sans dépasser le temps prévu
        for _ in range(len(yeux)):
            self.tour = (self.tour + 1) % len(yeux)
            yeux[self.tour].draw(self.monde)
            if time.perf_counter() - debut > BUDGET:
                break
        # On enlève le temps du dessin pour garder un rythme régulier
        passe = time.perf_counter() - debut
        self.compteur.ajouter(self.monde.t, passe)
        for eye in self.eyes:
            eye.ecrire(self.compteur.texte if self.compteur.visible else "")
        self.root.after(max(1, round((1 / self.options.fps - passe) * 1000)), self.tick)


if __name__ == "__main__":
    App(lire_options())
