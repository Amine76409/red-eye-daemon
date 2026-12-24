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

# On essaie d'importer la librairie "keyboard" (écoute le clavier partout).
# Si elle n'est pas installée, le mot de passe marche quand même, mais
# seulement quand une fenêtre du programme est active.
try:
    import keyboard
    HAS_KEYBOARD = True
except ImportError:
    HAS_KEYBOARD = False

# ---------------- Réglages ----------------
FPS = 15
FONT = ("Consolas", 8)
BG = "#050000"
MAX_EYES = 8              # nombre maximum de petites fenêtres
SHADES = " .:-=+*#%@"     # du plus sombre au plus clair
SECRET_CODE = "stop"      # mot de passe à taper pour tout fermer

# Couleurs pour le terminal (VS Code les affiche)
RED, YEL, GRY, RST = "\033[91m", "\033[93m", "\033[90m", "\033[0m"


def log(tag, msg, color=RED):
    print(f"{color}[{tag}]{RST} {msg}", flush=True)
