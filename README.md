# Red Eye Daemon 👁️

Un œil rouge en ASCII art qui **suit ta souris**… et qui refuse de se fermer.

- Approche la souris de la croix ❌ : il te surveille.
- Clique sur la croix : d'autres yeux apparaissent (ça double à chaque fois, jusqu'à un maximum).
- Insiste : un faux message **CRITICAL ERROR — CANNOT TERMINATE PROCESS** s'affiche.
- Insiste encore : les pupilles deviennent des **fentes de prédateur**.
- À la fin : un œil géant prend tout l'écran.

> Blague **sans danger** : il y a un nombre maximum d'yeux, le PC ne gèle pas.

## Lancer (le plus simple)

Double-clique sur **`lancer.bat`** : il installe les modules et démarre tout seul.
(Il faut juste que **Python** soit installé : https://www.python.org/downloads/ — coche "Add Python to PATH".)

## Lancer à la main

```bash
pip install -r requirements.txt
python eye_daemon.py
```

## Arrêter

- Tape le mot de passe **`stop`** (partout si la librairie `keyboard` est installée, sinon quand une fenêtre de l'œil est active).
- Si `keyboard` n'est pas installé, la touche **Échap** reste en secours.

## Comment ça marche

- `draw_eye()` dessine l'œil avec numpy : peau, blanc de l'œil avec veines, iris rouge, pupille (ronde ou en fente), reflets, paupières.
- L'iris se déplace vers la position de la souris (`winfo_pointerx/y`).
- `WM_DELETE_WINDOW` est intercepté : au lieu de fermer, le programme ouvre d'autres fenêtres.
- La librairie `keyboard` écoute le clavier au niveau système (même technique qu'un keylogger) pour détecter le mot de passe de sortie.
