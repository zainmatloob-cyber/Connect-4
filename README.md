# Connect 4 — Human vs AI

A simple Connect 4 game implemented in Python using `pygame`. The player plays against an AI opponent powered by a minimax search with alpha-beta pruning.

## Project files

- `main (1).py` — the main game script.
- `README.rmd` — existing notebook-style documentation.
- `README.md` — this file.

## Features

- 7x6 Connect 4 board
- Human vs AI gameplay
- AI uses heuristic evaluation and minimax search with alpha-beta pruning
- Drop animation and hover indicator
- Win, draw, restart, and quit support

## Requirements

- Python 3.8+
- `pygame`

## Install dependencies

```bash
pip install pygame
```

## Run the game

From the project folder, run:

```bash
python "main (1).py"
```

> Note: keep the quotes because the filename contains spaces and parentheses.

## Controls

- Move the mouse over a column to preview your drop position
- Click to drop a piece
- Press `R` to restart after the game ends
- Press `Q` or close the window to quit

## Gameplay

- Red pieces are the human player
- Yellow pieces are the AI
- The human player goes first
- The game ends when either player connects 4 in a row or the board fills
