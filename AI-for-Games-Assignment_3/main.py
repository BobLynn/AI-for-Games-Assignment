import math
import pygame
from simulation import StealthDecisionSimulation
from settings import *
from decision import UtilityDecision, FSMDecision
from vec2 import Vec2


def draw_text(surface, font, text, x, y, color=TEXT_COLOR):
    """小工具：把狀態文字畫到畫面上。"""
    surface.blit(font.render(text, True, color), (x, y))


def draw_world(screen, sim, font, debug=True):
    """依目前 simulation 狀態重畫整個世界，包含地圖、路徑、感知範圍與 HUD。"""
    screen.fill(BG_COLOR)
    # 背景格線對應 pathfinding 的 CELL_SIZE，方便觀察 A* 規劃出來的格子路線。
    for x in range(0, SCREEN_WIDTH, CELL_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, SCREEN_HEIGHT))
    for y in range(0, SCREEN_HEIGHT, CELL_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (0, y), (SCREEN_WIDTH, y))
    for obs in sim.obstacles:
        obs.draw(pygame, screen, WALL_COLOR)

    # Patrol route：守衛的巡邏閉環。
    for i, p in enumerate(sim.patrol_points):
        q = sim.patrol_points[(i + 1) % len(sim.patrol_points)]
        pygame.draw.line(screen, (80, 160, 100), p.as_tuple(), q.as_tuple(), 2)
        pygame.draw.circle(screen, (80, 180, 100), p.as_tuple(), 5)

    # Computed path：目前由 A* 算出的路徑 waypoint。
    if len(sim.current_path) >= 2:
        pygame.draw.lines(screen, PATH_COLOR, False, [p.as_tuple() for p in sim.current_path], 3)
    for p in sim.current_path[:12]:
        pygame.draw.circle(screen, PATH_COLOR, p.as_tuple(), 3)

    for n in sim.noises:
        # 聲音圈會隨著 age 衰減，視覺上代表聲音逐漸消失。
        r = int(HEARING_RANGE * n.strength * max(0.1, 1.0 - n.age / NOISE_LIFETIME))
        pygame.draw.circle(screen, (230, 170, 80), n.position.as_tuple(), r, 1)
        pygame.draw.circle(screen, (230, 170, 80), n.position.as_tuple(), 5)

    # Vision cone approximation：用兩條邊界線和弧線近似守衛視錐。
    guard = sim.guard
    facing = Vec2(math.cos(guard.orientation), math.sin(guard.orientation))
    if guard.velocity.length() < 4:
        facing = (sim.goal - guard.position).normalized()
    left_angle = math.atan2(facing.y, facing.x) - math.radians(VISION_ANGLE_DEG / 2)
    right_angle = math.atan2(facing.y, facing.x) + math.radians(VISION_ANGLE_DEG / 2)
    a = guard.position + Vec2(math.cos(left_angle), math.sin(left_angle)) * VISION_RANGE
    b = guard.position + Vec2(math.cos(right_angle), math.sin(right_angle)) * VISION_RANGE
    pygame.draw.line(screen, (120, 120, 70), guard.position.as_tuple(), a.as_tuple(), 1)
    pygame.draw.line(screen, (120, 120, 70), guard.position.as_tuple(), b.as_tuple(), 1)
    pygame.draw.arc(screen, (120, 120, 70), (guard.position.x - VISION_RANGE, guard.position.y - VISION_RANGE, VISION_RANGE*2, VISION_RANGE*2), left_angle, right_angle, 1)

    # Trails and agents：拖尾能看出玩家與守衛近期移動軌跡。
    for p in sim.guard.trail:
        pygame.draw.circle(screen, (120, 60, 60), p.as_tuple(), 2)
    for p in sim.player.trail:
        pygame.draw.circle(screen, (120, 120, 40), p.as_tuple(), 2)
    sim.player.draw(pygame, screen, PLAYER_COLOR)
    sim.guard.draw(pygame, screen, GUARD_COLOR)
    pygame.draw.circle(screen, (255, 255, 255), sim.goal.as_tuple(), 5, 1)

    y = 8
    draw_text(screen, font, "Assignment 3 - Decision Architectures and Adaptive Game AI", 8, y); y += 22
    draw_text(screen, font, f"Mode: {sim.mode_name.upper()} | State: {sim.brain.state} | Time: {sim.time:.1f}s", 8, y); y += 20
    draw_text(screen, font, f"Adaptive alertness: {getattr(sim.brain, 'alertness', 0.0):.2f} | Switches: {sim.brain.switch_count} | Replans: {sim.replans}", 8, y); y += 20
    if isinstance(sim.brain, UtilityDecision):
        scores = sim.brain.last_scores
        if scores:
            draw_text(screen, font, "Scores: " + "  ".join([f"{k}:{v:.0f}" for k, v in scores.items()]), 8, y); y += 20
    draw_text(screen, font, "Keys: 1 FSM | 2 Utility adaptive | 3 Utility static | N create noise | SPACE pause | R reset | TAB debug | ESC quit", 8, SCREEN_HEIGHT - 24)


def main():
    """Pygame 主迴圈：處理鍵盤事件、推進模擬、重畫畫面。"""
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("AI for Games Assignment 3")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 15)
    sim = StealthDecisionSimulation(decision_mode="fsm", scripted=True)
    paused = False
    debug = True
    running = True
    while running:
        # dt 以秒為單位，並限制最大值，避免視窗短暫卡住後物理更新一次跳太大。
        dt = min(0.05, clock.tick(FPS) / 1000.0)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_TAB:
                    debug = not debug
                elif event.key == pygame.K_r:
                    sim.reset()
                elif event.key == pygame.K_1:
                    # 1/2/3 用來快速比較 FSM、動態 Utility、固定 alertness Utility。
                    sim = StealthDecisionSimulation(decision_mode="fsm", scripted=True)
                elif event.key == pygame.K_2:
                    sim = StealthDecisionSimulation(decision_mode="utility", adaptive=True, scripted=True)
                elif event.key == pygame.K_3:
                    sim = StealthDecisionSimulation(decision_mode="utility", adaptive=False, scripted=True)
                elif event.key == pygame.K_n:
                    pos = Vec2(*pygame.mouse.get_pos())
                    sim.add_noise(pos, 1.0)
        if not paused:
            sim.step(dt)
        draw_world(screen, sim, font, debug)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
