import sys
import pygame
from navigation import NavigationSimulation
from settings import BACKGROUND, FPS, GRID, HEIGHT, SUCCESS_COLOR, TEXT, WIDTH
from vec2 import Vec2

def text(screen,font,x,y,s,c=TEXT): screen.blit(font.render(s,True,c),(x,y))
def bg(screen):
    for x in range(0, WIDTH, 40): pygame.draw.line(screen, GRID, (x,0), (x,HEIGHT), 1)
    for y in range(0, HEIGHT, 40): pygame.draw.line(screen, GRID, (0,y), (WIDTH,y), 1)
def obstacle(screen,o):
    pygame.draw.circle(screen,(145,145,150),o.pos.tuple(),o.radius); pygame.draw.circle(screen,(35,35,40),o.pos.tuple(),o.radius,2)
def agent(screen,font,a):
    if len(a.trail)>1:
        for i in range(1,len(a.trail)): pygame.draw.line(screen,a.color,a.trail[i-1].tuple(),a.trail[i].tuple(),2)
    f=a.forward(); r=Vec2(-f.y,f.x); tip=a.pos+f*(a.radius*1.2); rear=a.pos-f*(a.radius*.9)
    pts=[tip.tuple(),(rear+r*a.radius*.8).tuple(),(rear-r*a.radius*.8).tuple()]
    pygame.draw.polygon(screen,a.color,pts); pygame.draw.polygon(screen,(20,20,20),pts,2)
    if a.debug.get('follow_target'):
        pygame.draw.circle(screen,(255,230,120),a.debug['follow_target'].tuple(),7,2); pygame.draw.line(screen,(255,230,120),a.pos.tuple(),a.debug['follow_target'].tuple(),2)
    label=font.render(a.label,True,(240,240,240)); screen.blit(label,label.get_rect(center=(a.pos.x,a.pos.y-a.radius-12)))
def planning(screen,sim):
    if sim.representation=='grid' and sim.grid:
        for c in sim.grid.blocked:
            pygame.draw.rect(screen,(75,55,60),pygame.Rect(c[0]*sim.grid.cell_size,c[1]*sim.grid.cell_size,sim.grid.cell_size,sim.grid.cell_size))
    if sim.representation=='waypoint' and sim.graph:
        for i,es in sim.graph.edges.items():
            for j,_ in es: pygame.draw.line(screen,(70,90,110),sim.graph.pos(i).tuple(),sim.graph.pos(j).tuple(),1)
        for p in sim.graph.nodes.values(): pygame.draw.circle(screen,(120,150,180),p.tuple(),4)
    for i in range(1,len(sim.path)): pygame.draw.line(screen,(90,230,140),sim.path[i-1].tuple(),sim.path[i].tuple(),4)
    for p in sim.path: pygame.draw.circle(screen,(90,230,140),p.tuple(),4)

def main():
    pygame.init(); screen=pygame.display.set_mode((WIDTH,HEIGHT)); pygame.display.set_caption('AI for Games Assignment 2 - Navigation')
    clock=pygame.time.Clock(); font=pygame.font.SysFont('arial',18); small=pygame.font.SysFont('arial',15); sim=NavigationSimulation(); paused=False
    while True:
        dt=min(1/30, clock.tick(FPS)/1000)
        for e in pygame.event.get():
            if e.type==pygame.QUIT: pygame.quit(); sys.exit()
            if e.type==pygame.KEYDOWN:
                if e.key==pygame.K_ESCAPE: pygame.quit(); sys.exit()
                elif e.key==pygame.K_1: sim.load_scenario(1)
                elif e.key==pygame.K_2: sim.load_scenario(2)
                elif e.key==pygame.K_3: sim.load_scenario(3)
                elif e.key==pygame.K_4: sim.load_scenario(4)
                elif e.key==pygame.K_m: sim.cycle_representation()
                elif e.key==pygame.K_a: sim.cycle_algorithm()
                elif e.key==pygame.K_h: sim.cycle_heuristic()
                elif e.key==pygame.K_f: sim.cycle_following()
                elif e.key==pygame.K_r: sim.load_scenario(sim.scenario.index)
                elif e.key==pygame.K_SPACE: paused=not paused
            if e.type==pygame.MOUSEBUTTONDOWN and e.button==1: sim.set_goal(Vec2(*e.pos))
        if not paused and not sim.metrics.success: sim.update(dt)
        screen.fill(BACKGROUND); bg(screen); planning(screen,sim)
        for o in sim.scenario.obstacles: obstacle(screen,o)
        pygame.draw.circle(screen,sim.goal_agent.color,sim.goal_agent.pos.tuple(),sim.goal_agent.radius); pygame.draw.circle(screen,(30,30,30),sim.goal_agent.pos.tuple(),sim.goal_agent.radius,2)
        agent(screen,small,sim.player)
        r=sim.search_result; text(screen,font,12,10,sim.scenario.name)
        text(screen,font,12,34,f'Representation: {sim.representation}   Algorithm: {sim.algorithm}   Heuristic: {sim.heuristic}')
        text(screen,font,12,58,f'Following: {sim.following}   Expanded: {r.expanded}   Path cost: {r.total_cost:.1f}   Reached: {r.reached}')
        text(screen,font,12,82,f'Time: {sim.metrics.elapsed_time:.2f}s   Travel: {sim.metrics.travel_distance:.1f}   Collisions: {sim.metrics.collisions}')
        text(screen,font,12,106,f'Max deviation: {sim.metrics.max_deviation:.1f}   Success: {sim.metrics.success}',SUCCESS_COLOR if sim.metrics.success else TEXT)
        text(screen,small,12,HEIGHT-92,'1-4 scenario | M grid/waypoint | A Dijkstra/A* | H heuristic | F following')
        text(screen,small,12,HEIGHT-70,'R reset | SPACE pause | Left mouse set goal | ESC quit')
        text(screen,small,12,HEIGHT-48,sim.scenario.desc)
        pygame.display.flip()
if __name__=='__main__': main()
