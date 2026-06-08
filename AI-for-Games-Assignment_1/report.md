# Assignment 1 Report (P78123029)

## 1. Overview

This project is a small 2D sandbox written in Python and Pygame. The goal is to implement and test basic movement, steering, obstacle interaction, and behavior combination in a simple environment.

The project is intentionally kept basic. I used simple triangle agents and circle obstacles so that the focus stays on AI behavior instead of graphics.

## 2. System Design

### 2.1 File Structure

- `main.py`: Pygame loop, drawing, keyboard and mouse input.
- `simulation.py`: updates all entities and calls the selected behavior.
- `agent.py`: stores agent state such as position, velocity, orientation, and trajectory.
- `behaviors.py`: contains kinematic seek, kinematic arrive, steering seek, steering arrive, pursue, evade, and obstacle avoidance.
- `obstacle.py`: circle obstacle class.
- `scenarios.py`: predefined test scenarios.
- `metrics.py`: records elapsed time, path length, collisions, and success.

### 2.2 State Representation

Each agent stores:

- position
- velocity
- orientation
- max speed
- max acceleration
- trajectory points for the path trail

The trajectory is not stored every frame forever. I only add a new trail point when the agent moves a minimum distance, and I keep only a fixed number of recent points.

### 2.3 Update Loop

The program uses a time-based update with `dt`.

- For kinematic motion, the behavior returns a desired velocity.
- For steering motion, the behavior returns an acceleration.
- Velocity and position are then updated from the current state.

This keeps the motion state-based instead of directly teleporting the agent to the target.

## 3. Implemented Behaviors

### 3.1 Kinematic Behaviors

1. **Kinematic Seek**
   - Input: current position, target position
   - Output: desired velocity pointing to target
   - Main parameter: max speed

2. **Kinematic Arrive**
   - Input: current position, target position
   - Output: desired velocity with slowing near the goal
   - Main parameters: slow radius, stop radius

### 3.2 Steering Behaviors

1. **Steering Seek**
   - Output is acceleration instead of direct velocity.

2. **Steering Arrive**
   - Adds slowing and braking when close to the goal.

3. **Pursue**
   - Predicts the future target position using the target velocity.

4. **Evade**
   - Moves away from the predicted future position of the pursuer.

5. **Roam + FOV Chase (New Added)**
   - Goal: Make the player patrol randomly in the screen, but immediately chase the target once it is seen.
   - Roaming: The agent repeatedly samples a random waypoint inside the screen bounds (with margin), then uses steering arrive to move toward that waypoint. The waypoint is re-sampled when:
     - the agent gets close enough to the waypoint,
     - a short time limit expires (to avoid overly long straight segments),
     - or the agent hits the world boundary and bounces.
   - Perception (FOV): A forward-facing sector with a **60-degree** field of view and a finite view distance.
     - The target is considered visible if it is within the view distance and the angle between the agent forward vector and the direction to the target is within half-FOV.
   - Chase: When the target is visible, the behavior switches to pursue so the agent predicts the target's future position instead of aiming only at its current position.

### 3.3 Reactive Behavior

**Obstacle Avoidance** uses a simple look-ahead line in front of the agent. If the line intersects an expanded obstacle region, the agent generates an acceleration away from the obstacle.

### 3.4 Behavior Combination

The combined behavior is **Arrive + Obstacle Avoidance** using **priority-based arbitration**.

- If a threat is detected in front of the agent, obstacle avoidance is applied.
- Otherwise, steering arrive is applied.

I chose this method because it is easy to explain and easy to debug.

## 4. Experimental Setup

### Scenario 1: Open Space Goal Reaching

- No obstacles.
- The agent moves from left to right.
- Used to compare kinematic seek and kinematic arrive.

### Scenario 2: Obstacle Navigation

- Four static circle obstacles.
- The agent must reach the goal in the upper-right area.
- Used to compare steering arrive and combined behavior.

### Scenario 3: Moving Target

- The target moves with a simple wander behavior.
- Used to test pursue.

### Scenario 4: Failure Case (Narrow Gap)

- Four large obstacles form a narrow passage.
- Used to show a limitation of the simple obstacle avoidance method.

## 5. Metrics

The project records the following metrics:

- **Time**: time until success, or full simulation time if failed.
- **Path Length**: total travel distance of the player agent.
- **Collisions**: number of obstacle contacts.
- **Success**: whether the goal was reached.

## 6. Results

The following values were produced by `python evaluate.py` on the current implementation.

| Case | Time (s) | Path Length | Collisions | Success |
|---|---:|---:|---:|---|
| Scenario 1 + Kinematic Seek | 3.25 | 682.5 | 0 | True |
| Scenario 1 + Kinematic Arrive | 4.03 | 682.4 | 0 | True |
| Scenario 2 + Steering Arrive | 5.12 | 850.3 | 3 | True |
| Scenario 2 + Combined | 9.03 | 993.3 | 0 | True |
| Scenario 3 + Pursue | 4.68 | 752.5 | 1 | True |
| Scenario 4 + Combined | 20.00 | 210.9 | 0 | False |

## 7. Analysis

### 7.1 Kinematic Seek vs Kinematic Arrive

Kinematic seek reaches the target quickly, but it usually overshoots or stops less naturally because it always uses a high speed. Kinematic arrive slows down near the goal, so the stopping behavior is better.

### 7.2 Steering Arrive vs Combined Behavior

In the obstacle scenario, pure steering arrive does not consider obstacles, so it can collide while moving toward the goal. The combined behavior usually performs better because the reactive avoidance behavior can override the goal-directed motion when there is danger.

### 7.3 Pursue Behavior

Pursue works better than simple seek in the moving-target scenario because it predicts where the target will be instead of chasing only the current target position.

### 7.4 Roam + FOV Chase (新增)

This behavior adds a simple state switch driven by perception:

- When the target is outside the forward 60-degree sector, the player moves with random roaming so its heading changes over time and it explores the space.
- Once the target enters the sector, the player switches to chase immediately, which creates a clear “search then pursue” pattern.
- Boundary handling is important for roaming. After a bounce, the agent updates its forward direction from the reflected velocity and re-samples a new roaming waypoint so it does not get stuck sliding along the wall.

### 7.5 Interpretation of Numbers

- In **Scenario 1**, kinematic seek is slightly faster than kinematic arrive, but kinematic arrive has smoother stopping behavior near the goal.
- In **Scenario 2**, pure steering arrive reaches the target faster, but it hits obstacles 3 times. The combined behavior takes a longer path and needs more time, but it avoids collisions completely.
- In **Scenario 3**, pursue reaches the moving target successfully, but one collision still happens because the method only predicts motion and does not fully plan around obstacles.
- In **Scenario 4**, the combined behavior fails within the 20-second limit. This supports the claim that the local avoidance method is weak in a narrow passage.

## 8. Failure Case Discussion

The failure case is Scenario 4. The agent uses a very simple look-ahead collision check and a priority-based avoid rule. This works in open spaces, but it can fail in a narrow gap.

Observed issue:

- the agent may oscillate near the entrance,
- the agent may collide with one of the obstacles,
- or the agent may fail to pass through the gap within the time limit.

Reason:

- the avoidance method only reacts to the nearest immediate threat,
- it does not plan a full path through the passage,
- and the arbitration method may switch too often between “go to target” and “avoid obstacle”.

Possible improvements:

- add wall-feelers or multiple look-ahead rays,
- reduce speed near dense obstacles,
- use weighted blending instead of a hard switch,
- or add a higher-level path planning method.

## 9. Conclusion

This project satisfies the main requirements of the assignment with a simple and readable implementation. It includes kinematic motion, steering behaviors, obstacle interaction, a behavior combination method, and a failure case discussion. The main limitation is that the obstacle avoidance is local and reactive, so it does not always work in difficult layouts.
