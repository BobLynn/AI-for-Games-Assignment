import heapq, math
from dataclasses import dataclass

@dataclass
class SearchResult:
    path: list
    total_cost: float
    expanded: int
    reached: bool

def reconstruct(came, goal):
    p=[goal]
    while came[p[-1]] is not None:
        p.append(came[p[-1]])
    return list(reversed(p))

def dijkstra(start, goal, neighbors):
    heap=[(0,0,start)]; came={start:None}; cost={start:0}; expanded=0; c=1
    while heap:
        pri,_,cur=heapq.heappop(heap)
        if pri>cost.get(cur, math.inf): continue
        expanded+=1
        if cur==goal: return SearchResult(reconstruct(came,goal), cost[goal], expanded, True)
        for nxt,w in neighbors(cur):
            nc=cost[cur]+w
            if nc<cost.get(nxt, math.inf):
                cost[nxt]=nc; came[nxt]=cur; heapq.heappush(heap,(nc,c,nxt)); c+=1
    return SearchResult([], math.inf, expanded, False)

def astar(start, goal, neighbors, heuristic):
    heap=[(0,0,start)]; came={start:None}; cost={start:0}; expanded=0; c=1
    while heap:
        _,_,cur=heapq.heappop(heap); expanded+=1
        if cur==goal: return SearchResult(reconstruct(came,goal), cost[goal], expanded, True)
        for nxt,w in neighbors(cur):
            nc=cost[cur]+w
            if nc<cost.get(nxt, math.inf):
                cost[nxt]=nc; came[nxt]=cur; heapq.heappush(heap,(nc+heuristic(nxt,goal),c,nxt)); c+=1
    return SearchResult([], math.inf, expanded, False)

def manhattan(a,b,cell=32): return (abs(a[0]-b[0])+abs(a[1]-b[1]))*cell
def euclidean(a,b,cell=32): return math.hypot(a[0]-b[0],a[1]-b[1])*cell
def weighted(a,b,cell=32): return 1.35*euclidean(a,b,cell)
