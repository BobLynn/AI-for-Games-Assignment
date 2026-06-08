# AI for Games Assignment 2 - Navigation, Pathfinding, and Path Following

This project extends my Assignment 1 steering sandbox into a real-time 2D navigation system.

## Files

- `main.py`: Pygame visualization and controls
- `navigation.py`: scenarios, grid map, waypoint graph, metrics, path following, simulation
- `pathfinding.py`: Dijkstra, A*, and heuristics
- Assignment 1 files are retained: `agent.py`, `behaviors.py`, `vec2.py`, `obstacle.py`, etc.
- `evaluate_navigation.py`: controlled experiment script
- `navigation_results.csv`: sample experiment output
- `report.md`: report draft

## Install

```bash
pip install pygame
```

## Run

```bash
python main.py
```

## Controls

- `1/2/3/4`: switch test scenario
- `M`: switch representation: grid / waypoint graph
- `A`: switch algorithm: Dijkstra / A*
- `H`: switch heuristic: Manhattan / Euclidean / Weighted / Risk-aware
- `F`: switch path following: nearest / look-ahead / predictive
- `R`: reset current scenario
- `SPACE`: pause
- `Left Mouse`: set a new goal and replan
- `ESC`: quit

## Experiments

```bash
python evaluate_navigation.py > navigation_results.csv
```
