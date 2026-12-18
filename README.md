# Starfall Courier

[![Python CI](https://github.com/alireza2099/starfall-courier/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/alireza2099/starfall-courier/actions/workflows/ci.yml)

A small 2D arcade game written in Python with Tkinter, designed as a university programming practice project.

## Overview

Pilot a tiny spacecraft and collect falling golden stars while avoiding red meteors. Collect 15 stars to win. You start with three lives, and each meteor collision costs one life. The falling objects become faster as your score increases.

## Getting started

- Python 3.9 or later
- Tkinter (included in most desktop Python installations)
- A graphical desktop environment

On Ubuntu or Debian, install Tkinter if necessary:

```bash
sudo apt install python3-tk
```

From the project directory:

```bash
python3 game.py
```

On Windows, the equivalent command is `python game.py`.

## Controls

| Key | Action |
| --- | --- |
| Left / Right arrows or A / D | Move |
| Space | Start, pause, resume or replay |
| R | Restart |

## Project structure

```text
starfall-courier/
├── game.py
├── README.md
├── .gitignore
└── tests/
    └── test_game.py
```

## Learning objectives

- Object-oriented programming and data classes
- Game loops and time-based movement
- Collision detection and random object generation
- Keyboard events and GUI programming
- Separation of game logic and rendering
- Automated unit testing

## Running tests

```bash
python3 -m unittest discover -s tests -v
```

The tests exercise the game logic without opening a graphical window.

## Dependencies

No third-party Python packages or external game assets are required. All artwork is drawn using Tkinter's Canvas.
