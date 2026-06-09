# AI for Games – Assignment 2 Report (P78123029)

## 1. Scenario and Environment Design

In this assignment, the scenario is defined as an agent navigating from a start point to a goal while avoiding obstacles and considering different traversal costs.

The environment is designed with:
- Narrow passages
- Multiple possible routes
- High-cost regions (e.g., risky areas)

This setup helps highlight differences between algorithms and heuristics rather than making the problem trivial.

---

## 2. Map Representation

Two representations are implemented:

### (1) Grid-based
The environment is discretized into cells, where each cell is a node.

Pros:
- Simple and intuitive
- Easy to implement

Cons:
- Produces less smooth paths
- Larger search space

### (2) Waypoint Graph
Key points are selected as nodes, and edges connect them.

Pros:
- Fewer nodes → faster search
- More natural paths

Cons:
- Requires manual or additional design
- May miss valid paths

---

## 3. Pathfinding Algorithms

Implemented algorithms:

### Dijkstra
- No heuristic
- Guarantees shortest path
- Slower performance

### A*
- Uses heuristic to guide search
- Faster in most cases

---

## 4. Heuristic Design

Three heuristics are used:

- Manhattan distance  
- Euclidean distance  
- Risk-aware heuristic (custom)

The risk-aware heuristic adds penalties for high-cost regions, encouraging safer paths.

Observations:
- Manhattan works well for grid movement
- Euclidean produces smoother paths
- Risk-aware changes path behavior (not always shortest but safer)

---

## 5. Path Following

Three strategies are implemented:

1. Nearest node following  
2. Look-ahead  
3. Predictive  

Comparison:

- Nearest: unstable and jittery  
- Look-ahead: smoother  
- Predictive: best performance but more complex  

---

## 6. Experiments

Three experiments are conducted:

### Experiment 1: Representation
Compare grid vs waypoint graph  
→ waypoint graph is faster but sometimes less precise  

### Experiment 2: Heuristic
Compare different heuristics  
→ affects search order and path shape  

### Experiment 3: Path Following
Compare movement strategies  
→ affects smoothness and stability  

---

## 7. Analysis

Key observations:

- Representation affects the possible path structure  
- Heuristics affect search efficiency and path choice  
- Path following affects actual movement behavior  

For example, grid representation often produces sharp turns, which leads to jittery movement.

---

## 8. Failure Case

In narrow passages, the agent may get stuck or oscillate.

Reasons:
- Low path resolution  
- Poor following strategy  

Possible improvements:
- Increase grid resolution  
- Use look-ahead or predictive methods  

---

## 9. Conclusion

This assignment shows that:

- Pathfinding and movement are different problems  
- Design choices strongly affect system behavior  
- Heuristic design can change outcomes significantly  

Overall, A* with a proper heuristic gives the best balance between performance and path quality.
