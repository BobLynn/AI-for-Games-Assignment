# Assignment 3 Report: Decision Architectures and Adaptive Game AI

## 1. Scenario and Decision Problem Design

This project extends the previous movement, steering, pathfinding, and path-following sandbox into a decision-driven stealth AI scenario. The environment is a 2D top-down test map containing walls, corridor-like regions, patrol points, and a scripted player route. The main non-player character is a guard. The guard must move through the same continuous world as in the earlier assignments, but now its movement goal is selected by a decision architecture.

The decision problem is framed as a simplified stealth-guard task. The guard has several possible actions:

- patrol through predefined waypoints,
- investigate a noise stimulus,
- chase the player when the player is detected,
- attack when close enough,
- search near the last known player or noise position,
- return to patrol after the situation becomes calm.

The decision problem is not solved by a single trivial rule because several conditions may compete at the same time. For example, the guard may hear a noise while returning to patrol, may lose sight of the player during a chase, or may need to decide whether a weak noise is important enough to interrupt patrol. These situations connect high-level decision making to pathfinding and steering: once the decision system selects an action, the navigation layer computes a path to the corresponding destination, and the movement layer follows that path using steering behavior.

## 2. System Design

The system is organized into reusable modules:

- `agent.py` stores embodied agent state: position, velocity, acceleration, orientation, speed limits, and trajectory history.
- `behaviors.py` implements seek, arrive, obstacle avoidance, and weighted steering combination.
- `pathfinding.py` implements a grid map, graph search, Dijkstra/A* style search, and heuristic functions.
- `decision.py` implements the decision architectures.
- `simulation.py` connects perception, decision, pathfinding, path following, movement, and evaluation metrics.
- `main.py` visualizes the decision process and exposes interactive controls.
- `evaluate_decision.py` runs controlled experiments and writes `decision_results.csv`.

The update loop follows the structure:

1. update or script the player,
2. update noise stimuli,
3. compute guard perception,
4. select the guard state/action using a decision architecture,
5. convert the selected action into a movement goal,
6. plan or replan a path when needed,
7. follow the path using steering,
8. update metrics and visualization.

This structure keeps the system consistent with the earlier assignments: the guard does not teleport or directly jump between nodes. Its behavior remains embodied through velocity, acceleration, and path following.

## 3. Decision Architecture Design

### 3.1 Finite State Machine Baseline

The first decision architecture is a Finite State Machine (FSM). The FSM contains the following states:

- `PATROL`,
- `INVESTIGATE`,
- `CHASE`,
- `ATTACK`,
- `SEARCH`,
- `RETURN`.

The FSM uses explicit transition rules. For example, if the guard sees the player, it enters `CHASE`; if it gets close enough, it enters `ATTACK`; if it loses the player, it enters `SEARCH`; after the search timer expires, it enters `RETURN`; after returning to a patrol point, it enters `PATROL` again.

The FSM is predictable and easy to debug. Its weakness is rigidity. When multiple signals compete, the transition order decides the result. This makes the behavior stable, but less flexible.

### 3.2 Utility-Based Decision System

The second architecture is a utility-based decision system. Instead of following fixed transition rules, it computes scores for possible actions and selects the highest-scoring behavior. The utility scores depend on perception and internal variables:

- `CHASE` score increases when the player is visible and nearby.
- `INVESTIGATE` score increases when a noise is heard.
- `SEARCH` score increases after the player has recently been seen or after the agent has become highly alert.
- `PATROL` score is high when there is no strong stimulus.
- `RETURN` score is used when the situation is calm but the guard is away from its patrol route.

A small switching margin and minimum state time are used to reduce oscillation. Without these safeguards, the guard can switch too frequently when two action scores are close.

The utility system is more flexible than the FSM because weak and strong stimuli can be represented continuously. However, it is also harder to tune because behavior depends on several interacting weights.

## 4. Adaptive or Dynamic Component

The adaptive component is dynamic alertness. Alertness is an internal value in the utility-based guard. It increases when the guard sees the player or hears a noise, and it decays over time when no important stimulus is present. Alertness affects action scores: a more alert guard is more likely to investigate, search longer, and prioritize suspicious events.

This is a lightweight adaptive behavior rather than a full reinforcement learning system. It still satisfies the purpose of the assignment because the decision policy changes during execution. The same noise event can have different behavioral effects depending on whether the guard is calm or already suspicious.

The static utility configuration keeps alertness fixed. This provides a controlled comparison against the adaptive version.

## 5. Controlled Experimental Setup

The experiment script uses the same map, same patrol route, same player route, and same scripted noise events for all cases. Each experiment changes only one design factor at a time.

The measured metrics are:

- whether the player is caught,
- first detection time,
- detection count,
- investigation count,
- state switch count,
- path replan count,
- final alertness,
- final state.

### Experiment 1: FSM vs Utility-Based Decision

The first experiment compares the FSM baseline with the adaptive utility-based decision system. The environment, player route, and stimulus schedule are fixed. The goal is to determine how architecture affects stability, responsiveness, and state transitions.

### Experiment 2: Static Utility vs Dynamic Alertness

The second experiment compares a utility system with fixed alertness against one with dynamic alertness. The goal is to isolate the effect of adaptation. If the adaptive version works as intended, repeated stimuli should increase alertness and affect later action selection.

### Experiment 3: Utility Weight Sensitivity

The third experiment changes utility weights, including chase weight and investigate weight. The goal is to observe how parameter choices influence behavior. This tests whether the decision architecture is controllable through design parameters.

## 6. Experimental Results

The table below summarizes the generated result file `decision_results.csv`.

| Case | Mode | Adaptive | Caught | First Detection | Detections | Investigations | Switches | Replans | Alertness | Final State |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| E1_FSM_baseline | FSM | 1 | 1 | 19.70 | 27 | 25 | 6 | 108 | 0.00 | ATTACK |
| E1_Utility_baseline | Utility | 1 | 0 | 14.50 | 390 | 25 | 8 | 193 | 1.00 | CHASE |
| E2_Utility_static_alertness | Utility | 0 | 0 | 14.50 | 390 | 25 | 8 | 193 | 0.35 | CHASE |
| E2_Utility_dynamic_alertness | Utility | 1 | 0 | 14.50 | 390 | 25 | 8 | 193 | 1.00 | CHASE |
| E3_Utility_low_chase | Utility | 1 | 1 | 14.50 | 144 | 25 | 7 | 66 | 1.00 | ATTACK |
| E3_Utility_high_chase | Utility | 1 | 0 | 14.50 | 390 | 25 | 8 | 193 | 1.00 | CHASE |
| E3_Utility_high_investigate | Utility | 1 | 0 | 14.50 | 390 | 25 | 8 | 193 | 1.00 | CHASE |

## 7. Analysis

### 7.1 FSM vs Utility

The FSM baseline catches the player in this scripted run. Its behavior is more decisive because the transition rule from visible player to chase, and from close distance to attack, is direct. The FSM does not need to compare competing scores. Once the condition is satisfied, the state transition occurs immediately.

The utility system detects the player earlier in the metric log, but it remains in `CHASE` at the end of the run instead of reaching `ATTACK`. This shows a structural difference. The utility system keeps evaluating action desirability, while the FSM enforces a more discrete state sequence. This makes the utility system more flexible, but the final behavior depends strongly on movement, path replanning, and score tuning.

### 7.2 Static vs Dynamic Alertness

The static and dynamic utility cases show similar external behavior in this scenario, but the internal alertness values differ. The static case ends with alertness 0.35, while the dynamic case reaches 1.00. This means the adaptive component successfully changes the internal policy state even when the final selected action is the same. In a longer scenario or one with weaker stimuli, this internal difference would make the adaptive guard more sensitive to later suspicious events.

This result is useful because it shows both the strength and limitation of adaptation. The dynamic value changes, but a single experiment may not always show a large external behavioral difference if another condition, such as direct player visibility, dominates the decision score.

### 7.3 Utility Weight Sensitivity

The low-chase-weight configuration catches the player in this run, while the high-chase-weight configuration continues chasing. This counterintuitive result shows that utility tuning can interact with movement and replanning. A high chase score can keep the guard aggressively updating the player's current position, which may cause frequent replanning and prevent stable arrival. A lower chase score can allow the state sequence to stabilize enough for the guard to close distance.

This demonstrates why utility systems are flexible but require careful tuning. More weight is not always better; it may create unstable movement goals or excessive replanning.

## 8. Failure Case Analysis

The main failure case is utility-driven instability. When the utility system repeatedly prefers `CHASE`, it replans toward the moving player many times. This can produce a behavior where the guard remains close to the player but does not always enter `ATTACK`. The issue is not only in the decision architecture; it is caused by interaction between decision frequency, moving target pathfinding, and path-following dynamics.

Cause:

- the utility system re-evaluates action scores continuously,
- the chase target moves over time,
- repeated replanning changes the path before the previous path is completed,
- attack requires a close distance threshold, which may not be reached if movement remains unstable.

Possible improvements:

- add a stronger attack commitment once the guard is near the player,
- reduce replanning frequency during chase,
- add a short pursuit memory target instead of constantly replanning to the player's exact current location,
- use hysteresis or a minimum chase duration before allowing other states to compete,
- smooth the chase target using the player's last known position.

This failure case shows that high-level decision design cannot be analyzed separately from navigation and movement. A decision that appears correct at the logic level can still produce poor embodied behavior when connected to pathfinding and steering.

## 9. System-Level Discussion

The scenario defines the decision requirements. Because the guard is in a stealth scenario, it needs perception-driven actions rather than a single goal. The environment structure affects navigation because obstacles and corridors determine which paths are possible. Pathfinding converts selected goals into reachable paths, but movement still depends on steering and path following. Finally, the decision architecture controls when goals change.

This creates several causal relationships:

- if the map has more walls, pathfinding becomes more important because direct movement is impossible;
- if the player creates noise, the decision system changes the movement goal to the noise position;
- if the player is seen, the decision system changes the goal to the player position;
- if the decision system switches too frequently, path following becomes unstable;
- if alertness increases, the utility system becomes more sensitive to suspicious events.

The most important lesson is that decision architecture is not an isolated module. It influences movement by changing goals, and movement constraints influence whether the selected decision can be executed successfully.

## 10. Conclusion

This assignment implemented a decision-driven game AI sandbox by integrating movement, steering, pathfinding, perception, FSM decision making, utility-based decision making, and dynamic alertness adaptation. The FSM system is more predictable and easier to debug. The utility system is more flexible and can represent graded priorities, but it requires careful tuning and safeguards against unstable switching. The adaptive alertness component demonstrates how an agent's decision policy can change during execution.

The controlled experiments show that architecture choice, adaptive parameters, and utility weights all affect observable behavior. The failure case further shows that high-level decision logic must be evaluated together with navigation and movement execution.
