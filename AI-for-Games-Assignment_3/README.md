# AI for Games Assignment 3 - Decision Architectures and Adaptive Game AI

This project extends the previous Assignment 1 movement/steering sandbox and Assignment 2 navigation/pathfinding sandbox into a decision-driven stealth AI sandbox.

## Main Features

- Real-time 2D Pygame simulation
- Guard agent with movement, steering, pathfinding, path following, perception, and decision logic
- Player agent with deterministic scripted movement for repeatable tests
- Grid-map pathfinding using Dijkstra or A* infrastructure
- Vision/hearing-style perception with debug visualization
- Two decision architectures:
  - Finite State Machine (FSM)
  - Utility-based decision system
- Adaptive component:
  - dynamic alertness value that changes decision priorities during execution
- Controlled experiment script and CSV output

## Files

- `main.py`: Pygame interactive demo and visualization
- `simulation.py`: integrated decision/navigation simulation
- `decision.py`: FSM and utility-based decision systems
- `pathfinding.py`: grid map, Dijkstra/A*, and heuristics
- `agent.py`: embodied agent state and update loop
- `behaviors.py`: steering behaviors and obstacle avoidance
- `obstacle.py`: rectangular obstacle model
- `vec2.py`: simple 2D vector math
- `settings.py`: global parameters
- `evaluate_decision.py`: controlled experiment runner
- `decision_results.csv`: generated experiment output
- `report.md`: report draft
- `report.pdf`: PDF report

## Environment

- Python 3.10+
- Pygame

Install dependency:

```bash
pip install pygame
```

## Run Interactive Demo

```bash
python main.py
```

## Controls

- `1`: FSM baseline
- `2`: Utility-based decision system with dynamic alertness
- `3`: Utility-based decision system with fixed alertness
- `N`: create a noise stimulus at mouse position
- `R`: reset current demo
- `SPACE`: pause / resume
- `TAB`: toggle debug view
- `ESC`: quit

## Run Controlled Experiments

```bash
python evaluate_decision.py
```

This produces `decision_results.csv` and prints the same metrics to the terminal.

## Demo Scenario

The scenario is a simplified stealth-guard environment. The guard patrols through a map with walls and corridors. The player follows a deterministic route and creates noise events. The guard must decide whether to patrol, investigate noise, chase the player, search the last known location, return to patrol, or attack.

## Metrics

The evaluation script records:

- whether the player was caught
- first detection time
- number of detection frames
- number of investigation triggers
- number of decision state switches
- number of path replans
- final alertness value
- final decision state

## Notes

The purpose of this assignment is not visual polish. The focus is on demonstrating how decision architecture, navigation, movement, and adaptive behavior interact in a controlled AI sandbox.
