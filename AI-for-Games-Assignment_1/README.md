# AI for Games Assignment 1 - Basic Version

This project is a basic 2D sandbox for Assignment 1. It is split into multiple Python files so the logic is easier to read and explain.

## Files

- `main.py`: Pygame window and input handling
- `simulation.py`: world update logic
- `agent.py`: agent state and movement update
- `behaviors.py`: kinematic and steering behaviors
- `obstacle.py`: obstacle data and drawing
- `scenarios.py`: demo scenarios
- `metrics.py`: path length, time, collision, success
- `evaluate.py`: small script for printing metrics
- `report.md`: markdown report

## Environment

- Python 3.10+
- pygame

## Install

```bash
pip install pygame
```

## Run

```bash
python main.py
```

## Controls

- `1/2/3/4`: switch scenarios
- `Q`: kinematic seek
- `W`: kinematic arrive
- `A`: steering seek
- `S`: steering arrive
- `D`: pursue
- `F`: evade
- `G`: combined arrive + obstacle avoidance
- `R`: reset current scenario
- `TAB`: toggle debug view
- `Left Mouse`: move target position
- `ESC`: quit

## Metric Script

```bash
python evaluate.py
```

This prints one line per tested case in CSV style.
