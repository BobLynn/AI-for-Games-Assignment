import sys

import pygame

from settings import BACKGROUND, FPS, GRID, HEIGHT, MODE_LABELS, SUCCESS_COLOR, TEXT, WIDTH
from simulation import Simulation
from vec2 import Vec2

def draw_grid(screen: pygame.Surface) -> None:
    """
    畫背景格線。
    Draw the background grid.
    """
    for x in range(0, WIDTH, 40):
        pygame.draw.line(screen, GRID, (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, 40):
        pygame.draw.line(screen, GRID, (0, y), (WIDTH, y), 1)

def draw_text(screen, font, x, y, text, color=TEXT):
    image = font.render(text, True, color)
    screen.blit(image, (x, y))

def draw_trail(screen, trail, color):
    """
    畫出移動軌跡。
    Draw the movement trail.
    """
    if len(trail) < 2:
        return
    for i in range(1, len(trail)):
        width = 1 if i < len(trail) // 2 else 2
        pygame.draw.line(screen, color, trail[i - 1].tuple(), trail[i].tuple(), width)

def draw_agent(screen, font, agent, show_debug=True):
    """
    畫 agent 和 debug 資訊。
    Draw the agent and debug info.
    """
    draw_trail(screen, agent.trail, agent.color)

    forward = agent.forward()
    right = Vec2(-forward.y, forward.x)
    tip = agent.pos + forward * (agent.radius * 1.2)
    rear = agent.pos - forward * (agent.radius * 0.9)
    left = rear + right * (agent.radius * 0.8)
    right_pt = rear - right * (agent.radius * 0.8)

    pygame.draw.polygon(screen, agent.color, [tip.tuple(), left.tuple(), right_pt.tuple()])
    pygame.draw.polygon(screen, (20, 20, 20), [tip.tuple(), left.tuple(), right_pt.tuple()], 2)

    text = font.render(agent.label, True, (240, 240, 240))
    text_rect = text.get_rect(center=(agent.pos.x, agent.pos.y - agent.radius - 12))
    screen.blit(text, text_rect)

    if show_debug:
        if agent.debug.get('fov_left') is not None and agent.debug.get('fov_right') is not None:
            can_see = bool(agent.debug.get('fov_can_see'))
            fov_color = (255, 90, 90) if can_see else (255, 220, 120)
            pygame.draw.line(screen, fov_color, agent.pos.tuple(), agent.debug['fov_left'].tuple(), 2)
            pygame.draw.line(screen, fov_color, agent.pos.tuple(), agent.debug['fov_right'].tuple(), 2)
            if can_see and agent.debug.get('fov_target') is not None:
                pygame.draw.line(screen, fov_color, agent.pos.tuple(), agent.debug['fov_target'].tuple(), 2)

        vel_tip = agent.pos + agent.velocity
        if agent.velocity.length() > 60:
            vel_tip = agent.pos + agent.velocity.normalize() * 60
        pygame.draw.line(screen, (200, 240, 255), agent.pos.tuple(), vel_tip.tuple(), 2)
        if agent.debug.get('ahead') is not None:
            pygame.draw.line(screen, (255, 220, 120), agent.pos.tuple(), agent.debug['ahead'].tuple(), 2)
        if agent.debug.get('hit_point') is not None:
            pygame.draw.circle(screen, (255, 90, 90), agent.debug['hit_point'].tuple(), 5, 2)

def draw_obstacle(screen, obstacle, highlight=False):
    """
    畫障礙物。
    Draw one obstacle.
    """
    color = (255, 90, 90) if highlight else (150, 150, 150)
    pygame.draw.circle(screen, color, obstacle.pos.tuple(), obstacle.radius)
    pygame.draw.circle(screen, (40, 40, 40), obstacle.pos.tuple(), obstacle.radius, 2)

def main() -> None:
    """
    主程式迴圈。
    Main program loop.
    """
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption('AI for Games Assignment 1 - Basic Sandbox')
    clock = pygame.time.Clock()
    font = pygame.font.SysFont('arial', 18)
    small_font = pygame.font.SysFont('arial', 15)

    sim = Simulation()
    show_debug = True

    while True:
        # 用 dt 控制時間，避免綁死 frame rate。 / Use dt so movement is not frame-rate dependent.
        dt = min(1.0 / 30.0, clock.tick(FPS) / 1000.0)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit(0)
                elif event.key == pygame.K_1:
                    sim.load_scenario(1)
                elif event.key == pygame.K_2:
                    sim.load_scenario(2)
                elif event.key == pygame.K_3:
                    sim.load_scenario(3)
                elif event.key == pygame.K_4:
                    sim.load_scenario(4)
                elif event.key == pygame.K_q:
                    sim.mode = 'kin_seek'
                elif event.key == pygame.K_w:
                    sim.mode = 'kin_arrive'
                elif event.key == pygame.K_a:
                    sim.mode = 'seek'
                elif event.key == pygame.K_s:
                    sim.mode = 'arrive'
                elif event.key == pygame.K_d:
                    sim.mode = 'pursue'
                elif event.key == pygame.K_f:
                    sim.mode = 'evade'
                elif event.key == pygame.K_g:
                    sim.mode = 'combined'
                elif event.key == pygame.K_h:
                    sim.mode = 'roam_chase'
                elif event.key == pygame.K_r:
                    sim.load_scenario(sim.current_scenario.index, keep_mode=True)
                elif event.key == pygame.K_TAB:
                    show_debug = not show_debug

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                sim.set_target_position(Vec2(*event.pos))

        sim.update(dt)

        screen.fill(BACKGROUND)
        draw_grid(screen)

        for obstacle in sim.obstacles:
            draw_obstacle(screen, obstacle, highlight=(obstacle.obstacle_id == sim.highlight_id))

        draw_agent(screen, small_font, sim.target, show_debug=False)
        draw_agent(screen, small_font, sim.player, show_debug=show_debug)

        draw_text(screen, font, 12, 10, sim.current_scenario.name)
        draw_text(screen, font, 12, 34, f'Mode: {MODE_LABELS.get(sim.mode, sim.mode)}')
        draw_text(screen, font, 12, 58, f'Time: {sim.metrics.elapsed_time:.2f}s')
        draw_text(screen, font, 12, 82, f'Path Length: {sim.metrics.path_length:.1f}')
        draw_text(screen, font, 12, 106, f'Collisions: {sim.metrics.collision_count}')
        success_color = SUCCESS_COLOR if sim.metrics.success else TEXT
        draw_text(screen, font, 12, 130, f'Success: {sim.metrics.success}', success_color)
        draw_text(screen, small_font, 12, HEIGHT - 110, '1-4: scenarios   Q/W/A/S/D/F/G/H: modes   R: reset')
        draw_text(screen, small_font, 12, HEIGHT - 88, 'Mouse Left: move target   TAB: debug   ESC: quit')
        draw_text(screen, small_font, 12, HEIGHT - 66, sim.current_scenario.description)
        draw_text(screen, small_font, 12, HEIGHT - 44, 'Failure case is Scenario 4. The simple avoid logic may get stuck in the narrow gap.')

        pygame.display.flip()

if __name__ == '__main__':
    main()
