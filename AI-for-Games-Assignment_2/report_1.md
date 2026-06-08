# Assignment 2 Report Draft - Navigation, Pathfinding, and Path Following (P78123029)

## 1. Scenario and Environment Design

The system extends my Assignment 1 steering sandbox. The agent is no longer only reacting locally to a target or obstacle. Instead, it must plan a route through a structured 2D environment and then execute the computed path using continuous steering movement.

The main scenario is a goal-reaching navigation task. The agent starts in the lower-left area and must reach a goal in the upper-right area. The environment contains circular obstacles arranged into obstacle clusters. The layout intentionally creates several possible routes rather than a single obvious straight path. This lets the system compare how representation, algorithm, heuristic, and path-following strategy affect the final behavior.

The scenario constraints are:

- the agent cannot move through obstacle regions;
- the agent should use a computed path instead of direct seek;
- movement must be continuous and steering-based, not teleporting between nodes;
- the same environment is used when comparing representations and algorithms.

## 2. Map Representation

### Grid representation

The primary representation is a grid map. Each cell center is treated as a node. Edges connect passable neighboring cells. The implementation supports 8-connected movement. Diagonal edges cost `sqrt(2) * cell_size`; horizontal and vertical edges cost `cell_size`. Cells whose centers overlap an expanded obstacle radius are marked blocked. The obstacle radius is expanded by the agent radius so the path is planned for the body size of the agent, not only for a point.

This representation gives detailed local structure. It can represent narrow passages and curved detours more precisely, but it also creates more nodes for the search algorithm.

### Waypoint graph representation

The alternative representation is a manually constructed waypoint graph on the same environment. The nodes are sparse waypoint positions near route entrances, corners, and open areas. Edges are added only when a straight segment between two waypoints does not intersect an expanded obstacle.

This representation is more abstract. It searches fewer nodes, but the path depends strongly on waypoint placement. A missing waypoint can remove a valid route even if that route exists geometrically in the environment.

## 3. Pathfinding Algorithms and Heuristics

The project implements Dijkstra and A*. Dijkstra uses only accumulated path cost, so it expands outward broadly. A* adds a heuristic estimate to the goal, so it usually expands fewer nodes when the heuristic is informative.

Implemented heuristics:

1. Manhattan distance: assumes axis-aligned grid movement.
2. Euclidean distance: matches diagonal movement better.
3. Weighted Euclidean distance: favors goal-directed search more aggressively.
4. Risk-aware heuristic: adds a penalty near obstacles. This is my extension beyond a standard distance-only heuristic.

The risk-aware heuristic is useful for this map because some visually short routes pass close to obstacle boundaries. It can reduce unsafe movement during path following, although it is not guaranteed to preserve optimality in the same way as a pure admissible distance heuristic.

## 4. Path Following

The path returned by the planner is a discrete sequence of nodes, but the agent moves continuously using the steering update from Assignment 1.

Implemented strategies:

- Nearest waypoint following: moves toward the next waypoint in sequence.
- Look-ahead following: skips nearby points and targets a farther waypoint for smoother motion.
- Predictive following: selects the target based on a predicted future position of the agent.

The path-following layer demonstrates the gap between planning and execution. A path can be geometrically valid, but a fast steering agent can still overshoot corners or pass too close to obstacles.

## 5. Experimental Setup

The experiments vary one design factor at a time.

### Experiment 1: Representation

Fixed: Scenario 1, A*, Euclidean heuristic, look-ahead following.

Compared:

- Grid representation
- Waypoint graph representation

Purpose: observe how graph structure and abstraction change path shape, expanded nodes, and collision risk.

### Experiment 2: Algorithm and heuristic

Fixed: Scenario 1, grid representation, look-ahead following.

Compared:

- Dijkstra
- A* with Manhattan
- A* with Euclidean
- A* with Weighted Euclidean
- A* with Risk-aware heuristic

Purpose: compare node expansion, path cost, and execution safety.

### Experiment 3: Path following

Fixed: Scenario 3, grid representation, A*, Euclidean heuristic.

Compared:

- Nearest waypoint following
- Look-ahead following
- Predictive following

Purpose: compare smoothness, stability, deviation, and success rate in a sharp-turn environment.

## 6. Metrics

The experiment script reports:

- expanded nodes;
- planned path cost;
- success or failure;
- completion time;
- continuous travel distance;
- collisions;
- maximum deviation from the planned path.

These metrics connect the planning layer to the movement layer. For example, expanded node count belongs to pathfinding, while collision and deviation reveal how well the path can actually be executed.

## 7. Analysis

In my system, the grid representation usually expands more nodes than the waypoint graph because the grid contains many local cells. However, the grid path is more faithful to the obstacle geometry. The waypoint graph may search very quickly, but its path quality depends on whether the hand-placed waypoints capture useful entrances and turns.

Dijkstra is reliable but expands broadly because it has no goal direction. A* changes the exploration order by preferring nodes that appear closer to the goal. Manhattan distance can be very aggressive on this 8-connected grid because it does not model diagonal distance as naturally as Euclidean distance. Weighted Euclidean expands fewer nodes in some cases, but it can also bias the search toward paths that are shorter in estimated distance but less safe during continuous following.

The risk-aware heuristic changes behavior by increasing the priority cost of cells close to obstacles. This does not only affect runtime; it affects the shape of the chosen path. In this map, safer paths tend to leave more clearance around obstacle clusters, which reduces collision risk when the steering agent cuts corners.

Path following also changes the final result. Nearest waypoint following is easy to understand but can produce stop-and-turn behavior at each node. Look-ahead following is smoother because the agent targets farther points and does not chase every small grid corner. Predictive following can be smoother at moderate speed, but it can also select a future target too early and deviate more from the planned path in tight turns.

## 8. Failure Case

Scenario 4 is the failure case. The planner may find a valid grid path through the narrow passage, but the continuous agent may still fail or collide.

The cause is the mismatch between discrete planning and dynamic execution. The grid path only says which cells are passable. It does not directly control acceleration, turning radius, or overshoot. When the passage is narrow, even a small deviation from the planned path can cause collision with the expanded obstacle boundary.

Possible improvements:

- reduce maximum speed near narrow passages;
- use a larger clearance penalty in planning;
- smooth the path after search;
- add local collision recovery;
- increase obstacle inflation during planning.

## 9. Conclusion

This Assignment 2 system extends the Assignment 1 steering code into a complete navigation pipeline. It includes scenario design, grid and waypoint representations, Dijkstra, A*, multiple heuristics, continuous path following, controlled experiments, and a failure case. The main lesson is that navigation behavior is produced by several connected design layers. A change in representation affects the path, and the path then affects the movement behavior of the steering agent.
