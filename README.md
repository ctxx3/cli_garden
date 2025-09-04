# Multiplayer Terminal Game

A simple multiplayer game where players control colored squares in the terminal.

## Features
- Real-time multiplayer
- Choose to host or join a game
- Pick your player color
- Move with arrow keys
- Pretty terminal display with colors

## How to Run

1. Ensure Python 3.13 is installed and virtual environment is set up.
2. Install dependencies: `pip install windows-curses`
3. To start: Run `python client.py`
4. Choose 1 to host (starts server), or 2 to join
5. Pick a color (1-7)
6. Use arrow keys to move, 'q' to quit

## Multiplayer
- One player hosts the game by choosing "Host"
- Other players join by choosing "Join"
- All players see each other's positions in real-time

## Files
- `server.py`: Game server
- `client.py`: Game client
- `README.md`: This file
