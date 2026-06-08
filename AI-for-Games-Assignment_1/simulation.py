import random

from agent import Agent
from behaviors import (
    combined_arrive_and_avoid,
    evade,
    kinematic_arrive,
    kinematic_seek,
    pursue,
    roam_and_fov_chase,
    steering_arrive,
    steering_seek,
    wander,
)
from metrics import Metrics
from scenarios import build_scenario
from settings import HEIGHT, PLAYER_COLOR, TARGET_COLOR, WIDTH, WORLD_MARGIN
from vec2 import Vec2

class Simulation:
    """
    管理整個模擬狀態。
    Manage the simulation state.
    """

    def __init__(self) -> None:
        """
        建立模擬器。
        Create the simulator.
        """
        self.random_seed = 7
        self.player = Agent('Player', Vec2(0, 0), PLAYER_COLOR, radius=16, max_speed=210, max_accel=420)
        self.target = Agent('Target', Vec2(0, 0), TARGET_COLOR, radius=14, max_speed=160, max_accel=320)
        self.metrics = Metrics()
        self.mode = 'combined'
        self.current_scenario = None
        self.obstacles = []
        self.highlight_id = None
        self.load_scenario(2, keep_mode=False)

    def load_scenario(self, index: int, keep_mode: bool = False) -> None:
        """
        載入一個情境。
        Load one scenario.
        """
        random.seed(self.random_seed + index)
        scenario = build_scenario(index)
        self.current_scenario = scenario
        self.obstacles = scenario.obstacles

        self.player.reset(scenario.player_start)
        self.player.max_speed = 210
        self.player.max_accel = 420

        self.target.reset(scenario.target_start)
        self.target.max_speed = 160
        self.target.max_accel = 320
        self.target.velocity = scenario.target_initial_velocity.copy()
        if self.target.velocity.length_squared() > 1e-6:
            self.target.orientation_deg = self.target.velocity.as_polar()[1]
        self.target.wander_angle = 20.0

        if scenario.index == 4:
            self.player.max_speed = 230
            self.player.max_accel = 420

        if not keep_mode:
            self.mode = scenario.default_mode

        self.metrics.reset(self.player.pos)
        self.player.debug = {}
        self.highlight_id = None

    def set_target_position(self, pos: Vec2) -> None:
        """
        把 target 移到滑鼠位置。
        Move the target to the mouse position.
        """
        self.target.pos = pos.copy()
        self.target.add_trail_point()

    def update(self, dt: float) -> None:
        """
        更新一個時間步。
        Advance one simulation step.
        """
        self.player.debug = {}
        self.highlight_id = None

        if self.current_scenario.moving_target:
            target_accel = wander(self.target, dt)
            self.target.apply_steering(target_accel, dt)
            self.target.keep_in_bounds(WIDTH, HEIGHT, bounce=True)

        if self.mode == 'kin_seek':
            desired_velocity = kinematic_seek(self.player, self.target.pos)
            self.player.apply_kinematic(desired_velocity, dt)
        elif self.mode == 'kin_arrive':
            desired_velocity = kinematic_arrive(self.player, self.target.pos)
            self.player.apply_kinematic(desired_velocity, dt)
        elif self.mode == 'seek':
            accel = steering_seek(self.player, self.target.pos)
            self.player.apply_steering(accel, dt)
        elif self.mode == 'arrive':
            accel = steering_arrive(self.player, self.target.pos)
            self.player.apply_steering(accel, dt)
        elif self.mode == 'pursue':
            accel = pursue(self.player, self.target)
            self.player.apply_steering(accel, dt)
        elif self.mode == 'evade':
            accel = evade(self.player, self.target)
            self.player.apply_steering(accel, dt)
        elif self.mode == 'roam_chase':
            accel, debug = roam_and_fov_chase(self.player, self.target, dt, WIDTH, HEIGHT, WORLD_MARGIN)
            self.player.debug = debug
            self.player.apply_steering(accel, dt)
        else:
            accel, debug = combined_arrive_and_avoid(self.player, self.target.pos, self.obstacles)
            self.player.debug = debug
            self.highlight_id = debug.get('threat_id')
            self.player.apply_steering(accel, dt)

        self.player.keep_in_bounds(WIDTH, HEIGHT, bounce=(self.mode == 'roam_chase'))

        success_radius = 18 if self.current_scenario.index in (1, 2, 4) else 28
        success_now = (self.player.pos - self.target.pos).length() <= success_radius
        self.metrics.update(self.player, self.obstacles, dt, success_now)
