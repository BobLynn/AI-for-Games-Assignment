from navigation import NavigationSimulation

def run_case(scenario, representation, algorithm, heuristic, following, max_time=12.0):
    sim=NavigationSimulation(); sim.representation=representation; sim.algorithm=algorithm; sim.heuristic=heuristic; sim.following=following; sim.load_scenario(scenario)
    dt=1/60
    for _ in range(int(max_time/dt)):
        if sim.metrics.success: break
        sim.update(dt)
    r=sim.search_result
    return {'scenario':scenario,'representation':representation,'algorithm':algorithm,'heuristic':heuristic,'following':following,'expanded_nodes':r.expanded,'path_cost':round(r.total_cost,2),'success':sim.metrics.success,'time':round(sim.metrics.success_time or max_time,2),'travel_distance':round(sim.metrics.travel_distance,2),'collisions':sim.metrics.collisions,'max_deviation':round(sim.metrics.max_deviation,2)}

def main():
    cases=[(1,'grid','dijkstra','euclidean','lookahead'),(1,'grid','astar','manhattan','lookahead'),(1,'grid','astar','euclidean','lookahead'),(1,'grid','astar','weighted','lookahead'),(1,'grid','astar','risk','lookahead'),(1,'waypoint','astar','euclidean','lookahead'),(3,'grid','astar','euclidean','nearest'),(3,'grid','astar','euclidean','lookahead'),(3,'grid','astar','euclidean','predictive'),(4,'grid','astar','euclidean','lookahead')]
    rows=[run_case(*c) for c in cases]; keys=list(rows[0].keys()); print(','.join(keys))
    for row in rows: print(','.join(str(row[k]) for k in keys))
if __name__=='__main__': main()
