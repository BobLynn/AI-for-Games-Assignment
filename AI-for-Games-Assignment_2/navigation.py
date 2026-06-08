import math
from dataclasses import dataclass, field
from vec2 import Vec2
from obstacle import Obstacle
from settings import WIDTH, HEIGHT, PLAYER_COLOR, TARGET_COLOR
from agent import Agent
from behaviors import steering_seek, steering_arrive
from pathfinding import dijkstra, astar, manhattan, euclidean, weighted
from utils import distance_point_to_segment, clamp_length

def segment_blocked(a,b,obs,rad=16,pad=4):
    for o in obs:
        d,_,_=distance_point_to_segment(o.pos,a,b)
        if d<=o.radius+rad+pad: return True
    return False

def point_blocked(p,obs,rad=16,pad=4): return any((p-o.pos).length()<=o.radius+rad+pad for o in obs)

@dataclass
class NavScenario:
    index:int; name:str; start:Vec2; goal:Vec2; obstacles:list; desc:str

def build_nav_scenario(i=1):
    if i==2: return NavScenario(2,'Scenario 2: Risk Corridor',Vec2(90,555),Vec2(865,85),[Obstacle(1,Vec2(300,480),68),Obstacle(2,Vec2(455,350),82),Obstacle(3,Vec2(610,230),68),Obstacle(4,Vec2(715,505),62),Obstacle(5,Vec2(220,185),54)],'Short route passes near obstacles; safe route is longer.')
    if i==3: return NavScenario(3,'Scenario 3: Sharp Turns',Vec2(95,320),Vec2(865,320),[Obstacle(1,Vec2(370,230),82),Obstacle(2,Vec2(370,410),82),Obstacle(3,Vec2(570,160),78),Obstacle(4,Vec2(570,480),78),Obstacle(5,Vec2(710,320),65)],'Zig-zag passage for path-following comparison.')
    if i==4: return NavScenario(4,'Scenario 4: Failure Case - Narrow Passage',Vec2(95,320),Vec2(865,320),[Obstacle(1,Vec2(390,240),86),Obstacle(2,Vec2(390,400),86),Obstacle(3,Vec2(580,240),86),Obstacle(4,Vec2(580,400),86)],'Planner can find a path, but continuous following may overshoot in the gap.')
    return NavScenario(1,'Scenario 1: Planned Navigation Sandbox',Vec2(95,555),Vec2(865,85),[Obstacle(1,Vec2(250,445),62),Obstacle(2,Vec2(380,300),76),Obstacle(3,Vec2(545,445),72),Obstacle(4,Vec2(675,255),70),Obstacle(5,Vec2(770,500),52)],'Main map with several valid routes around obstacle clusters.')

class GridMap:
    def __init__(self,w,h,cell,obs,rad=16,diag=True):
        self.width=w; self.height=h; self.cell_size=cell; self.obstacles=obs; self.agent_radius=rad; self.allow_diagonal=diag; self.cols=w//cell; self.rows=h//cell; self.blocked=set()
        for y in range(self.rows):
            for x in range(self.cols):
                if point_blocked(self.cell_to_world((x,y)), obs, rad): self.blocked.add((x,y))
    def cell_to_world(self,c): return Vec2((c[0]+.5)*self.cell_size,(c[1]+.5)*self.cell_size)
    def world_to_cell(self,p): return (max(0,min(self.cols-1,int(p.x//self.cell_size))), max(0,min(self.rows-1,int(p.y//self.cell_size))))
    def passable(self,c): return 0<=c[0]<self.cols and 0<=c[1]<self.rows and c not in self.blocked
    def nearest_passable(self,c):
        if self.passable(c): return c
        q=[c]; seen={c}
        while q:
            x,y=q.pop(0)
            for nx in range(x-1,x+2):
                for ny in range(y-1,y+2):
                    n=(nx,ny)
                    if n in seen or not (0<=nx<self.cols and 0<=ny<self.rows): continue
                    if self.passable(n): return n
                    seen.add(n); q.append(n)
        return c
    def neighbors(self,c):
        dirs=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)] if self.allow_diagonal else [(1,0),(-1,0),(0,1),(0,-1)]
        out=[]; x,y=c
        for dx,dy in dirs:
            n=(x+dx,y+dy)
            if not self.passable(n): continue
            if dx and dy and (not self.passable((x+dx,y)) or not self.passable((x,y+dy))): continue
            out.append((n,(math.sqrt(2) if dx and dy else 1)*self.cell_size))
        return out
    def risk_penalty(self,c):
        p=self.cell_to_world(c); clear=min((p-o.pos).length()-o.radius for o in self.obstacles)
        return max(0,(130-clear)/130) if clear<130 else 0

class WaypointGraph:
    def __init__(self,w,h,obs,rad=16): self.width=w; self.height=h; self.obstacles=obs; self.rad=rad; self.nodes={}; self.edges={}
    def build(self,start,goal):
        pts=[start,goal,Vec2(115,110),Vec2(115,530),Vec2(260,120),Vec2(260,525),Vec2(420,120),Vec2(420,520),Vec2(570,120),Vec2(570,520),Vec2(720,125),Vec2(720,520),Vec2(850,125),Vec2(850,520),Vec2(500,230),Vec2(500,410),Vec2(330,320),Vec2(665,320)]
        pts=[p for p in pts if not point_blocked(p,self.obstacles,self.rad,0)]
        self.nodes={i:p for i,p in enumerate(pts)}; self.edges={i:[] for i in self.nodes}
        for i,a in self.nodes.items():
            for j,b in self.nodes.items():
                if j<=i: continue
                d=(a-b).length()
                if d<=360 and not segment_blocked(a,b,self.obstacles,self.rad,2): self.edges[i].append((j,d)); self.edges[j].append((i,d))
    def neighbors(self,n): return self.edges.get(n,[])
    def pos(self,n): return self.nodes[n]

@dataclass
class NavMetrics:
    elapsed_time:float=0; travel_distance:float=0; collisions:int=0; max_deviation:float=0; success:bool=False; success_time:float|None=None; last:Vec2=field(default_factory=Vec2); active:set=field(default_factory=set)
    def reset(self,start): self.elapsed_time=0; self.travel_distance=0; self.collisions=0; self.max_deviation=0; self.success=False; self.success_time=None; self.last=start.copy(); self.active=set()
    def update(self,agent,obs,path,dt,success):
        self.elapsed_time+=dt; self.travel_distance+=(agent.pos-self.last).length(); self.last=agent.pos.copy()
        cur={o.obstacle_id for o in obs if (agent.pos-o.pos).length()<=agent.radius+o.radius}; self.collisions+=len(cur-self.active); self.active=cur
        if path: self.max_deviation=max(self.max_deviation,min((agent.pos-p).length() for p in path))
        if success and not self.success: self.success=True; self.success_time=self.elapsed_time

def follow_nearest(agent,path,state):
    if not path: return Vec2(),{}
    i=max(0,min(state.get('i',0),len(path)-1))
    while i<len(path)-1 and (agent.pos-path[i]).length()<24: i+=1
    state['i']=i; target=path[i]
    return (steering_arrive(agent,target,90,10) if i==len(path)-1 else steering_seek(agent,target)), {'follow_target':target,'waypoint_index':i}

def follow_lookahead(agent,path,state,dist=72):
    if not path: return Vec2(),{}
    i=max(0,min(state.get('i',0),len(path)-1))
    while i<len(path)-1 and (agent.pos-path[i]).length()<dist: i+=1
    state['i']=i; target=path[i]
    return (steering_arrive(agent,target,120,10) if i==len(path)-1 else steering_seek(agent,target)), {'follow_target':target,'waypoint_index':i}

def follow_predictive(agent,path,state):
    # Predictive variant: choose a farther target to account for future motion.
    return follow_lookahead(agent, path, state, dist=96)

class NavigationSimulation:
    def __init__(self):
        self.player=Agent('Agent',Vec2(),PLAYER_COLOR,16,190,380); self.goal_agent=Agent('Goal',Vec2(),TARGET_COLOR,14,0,0)
        self.metrics=NavMetrics(); self.representation='grid'; self.algorithm='astar'; self.heuristic='euclidean'; self.following='lookahead'; self.cell_size=32; self.grid=None; self.graph=None; self.path=[]; self.search_result=None; self.state={}; self.load_scenario(1)
    def load_scenario(self,i): self.scenario=build_nav_scenario(i); self.player.reset(self.scenario.start); self.goal_agent.reset(self.scenario.goal); self.metrics.reset(self.player.pos); self.state={}; self.replan()
    def set_goal(self,p): self.scenario.goal=p.copy(); self.goal_agent.reset(p); self.state={}; self.replan()
    def cycle_representation(self): self.representation='waypoint' if self.representation=='grid' else 'grid'; self.replan()
    def cycle_algorithm(self): self.algorithm='dijkstra' if self.algorithm=='astar' else 'astar'; self.replan()
    def cycle_heuristic(self):
        o=['manhattan','euclidean','weighted','risk']; self.heuristic=o[(o.index(self.heuristic)+1)%len(o)]; self.replan()
    def cycle_following(self):
        o=['nearest','lookahead','predictive']; self.following=o[(o.index(self.following)+1)%len(o)]; self.state={}
    def _h(self,g):
        if self.heuristic=='manhattan': return lambda a,b: manhattan(a,b,g.cell_size)
        if self.heuristic=='weighted': return lambda a,b: weighted(a,b,g.cell_size)
        if self.heuristic=='risk': return lambda a,b: euclidean(a,b,g.cell_size)+84*g.risk_penalty(a)
        return lambda a,b: euclidean(a,b,g.cell_size)
    def replan(self):
        if self.representation=='grid':
            self.grid=GridMap(WIDTH,HEIGHT,self.cell_size,self.scenario.obstacles,self.player.radius); self.graph=None
            s=self.grid.nearest_passable(self.grid.world_to_cell(self.player.pos)); t=self.grid.nearest_passable(self.grid.world_to_cell(self.goal_agent.pos))
            self.search_result=dijkstra(s,t,self.grid.neighbors) if self.algorithm=='dijkstra' else astar(s,t,self.grid.neighbors,self._h(self.grid))
            self.path=[self.grid.cell_to_world(c) for c in self.search_result.path]
        else:
            self.graph=WaypointGraph(WIDTH,HEIGHT,self.scenario.obstacles,self.player.radius); self.graph.build(self.player.pos,self.goal_agent.pos); self.grid=None
            h=lambda a,b:(self.graph.pos(a)-self.graph.pos(b)).length()
            self.search_result=dijkstra(0,1,self.graph.neighbors) if self.algorithm=='dijkstra' else astar(0,1,self.graph.neighbors,h)
            self.path=[self.graph.pos(n) for n in self.search_result.path]
        self.state={}
    def update(self,dt):
        if not self.path: self.metrics.update(self.player,self.scenario.obstacles,self.path,dt,False); return
        if self.following=='nearest': acc,dbg=follow_nearest(self.player,self.path,self.state)
        elif self.following=='predictive': acc,dbg=follow_predictive(self.player,self.path,self.state)
        else: acc,dbg=follow_lookahead(self.player,self.path,self.state)
        self.player.debug=dbg; self.player.apply_steering(acc,dt); self.player.keep_in_bounds(WIDTH,HEIGHT); self.metrics.update(self.player,self.scenario.obstacles,self.path,dt,(self.player.pos-self.goal_agent.pos).length()<=20)
