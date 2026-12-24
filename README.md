# Red Eye Daemon 👁️

Un œil rouge en ASCII art qui **suit ta souris**… et qui refuse de se fermer.

- Approche la souris de la croix ❌ : il te surveille.
- Clique sur la croix : **50 autres yeux** s'ouvrent en rafale.
- Insiste : un faux message **CRITICAL ERROR — CANNOT TERMINATE PROCESS** s'affiche.
- Insiste encore : les pupilles deviennent des **fentes de prédateur**.
- À la fin : un œil géant prend tout l'écran.
- Ne bouge plus pendant 20 secondes : il s'endort… jusqu'à ce que tu bouges.
- Plus tu insistes, plus l'œil se remplit de sang, et l'image bugge.

> Blague **sans danger** : il y a un nombre maximum d'yeux (50), le PC ne gèle pas.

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

## Options

```bash
python eye_daemon.py --fps 30 --yeux 4 --taille 14
```

| Option | Rôle | Normal |
|---|---|---|
| `--fps` | images par seconde (5 à 144) | 60 |
| `--yeux` | nombre de petits yeux qui s'ouvrent (0 à 50) | 50 |
| `--taille` | taille des lettres (6 à 30) | 11 |

La touche **F3** affiche la vitesse en direct.

## Vitesse

Temps pour une image, mesuré avec `mesure.py` (Linux, 2 cœurs, écran virtuel) :

| | Avant | Maintenant |
|---|---|---|
| Œil normal | 87 ms | 2,5 ms |
| Plein écran | 530 ms | 7 ms |

Comment c'est possible :

1. Chaque case est **un seul nombre** (couleur + lettre).
2. La peau et le blanc de l'œil sont calculés **une seule fois**.
3. L'iris est calculé **seulement dans sa zone**.
4. Les lettres sont **dessinées à l'avance** dans toutes les couleurs, puis recopiées.
5. L'image est coupée en blocs : seuls ceux qui **changent** vont à l'écran.
6. Avec 50 yeux, chacun est dessiné **à son tour**, sans dépasser 12 ms par image.
7. Si rien ne bouge, il n'y a **aucun calcul**.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `eye_daemon.py` | le programme : fenêtres, colère, mot de passe |
| `fenetre.py` | une fenêtre avec un œil (regard, clignement, sommeil) |
| `dessin.py` | le calcul de l'œil avec numpy |
| `rendu.py` | transforme le calcul en image |
| `monde.py` | l'heure, la souris et l'humeur, partagées par tous les yeux |
| `reglages.py` | tous les réglages |
| `options.py`, `compteur.py` | options de lancement, compteur F3 |
| `mesure.py`, `tests/` | mesure de vitesse et tests (`python -m unittest`) |

## Le clavier

La librairie `keyboard` écoute le clavier partout, pour reconnaître le mot de passe.
Le programme garde seulement les **4 dernières lettres** en mémoire : rien n'est enregistré ni envoyé.
