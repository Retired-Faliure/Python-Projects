# Desert Rider: Extreme

A 2D motorcycle dodging game built with Python and Pygame. The player steers through a desert road, avoids traffic and obstacles, earns points for distance and near misses, and tries to beat a locally saved high score.

## Features
- Keyboard steering with **A/D** or **Left/Right**
- Menu, pause, game-over and restart states
- Traffic cars, rocks and road barriers
- Increasing game speed and score tracking
- Near-miss bonuses, particles and generated sound effects
- Mute toggle (**M**)
- Local best-score persistence in `desert_rider_best.txt`

## Requirements
- Python 3.10+
- Pygame 2.5+

## Run on Windows
Open PowerShell in this folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python bike_game.py
```

If PowerShell blocks activation, run the game with the virtual environment interpreter directly:
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe bike_game.py
```

## Controls

| Key | Action |
|---|---|
| A / Left Arrow | Steer left |
| D / Right Arrow | Steer right |
| Enter / Space | Start, resume or play again |
| P | Pause / resume |
| M | Mute / unmute |
| Esc | Return to the main menu |

## Files
- `bike_game.py` — game source
- `desert_rider_best.txt` — local high-score file, created/updated while playing
- `requirements.txt` — Python dependency

The high-score file is local to this project folder. Delete it only if you want to reset your personal best.

## Known limitations
This is a single-player desktop game. Audio is optional; if the system cannot initialize the audio device, the game continues without sound.
