import math
from dataclasses import dataclass, field

from vec2 import Vec2
from settings import WORLD_MARGIN
from utils import clamp_length

@dataclass
class Agent:
    """
    儲存 agent 的基本狀態。
    Store the basic agent state.
    """

    label: str
    pos: Vec2
    color: tuple[int, int, int]
    radius: float = 15.0
    max_speed: float = 200.0
    max_accel: float = 400.0
    velocity: Vec2 = field(default_factory=Vec2)
    orientation_deg: float = 0.0
    trail: list[Vec2] = field(default_factory=list)
    trail_min_distance: float = 12.0
    trail_max_points: int = 60
    wander_angle: float = 0.0
    roam_target: Vec2 | None = None
    roam_retarget_timer: float = 0.0
    roam_retarget_limit: float = 0.0
    just_bounced: bool = False
    debug: dict = field(default_factory=dict)

    def reset(self, pos: Vec2) -> None:
        """
        重設位置、速度和軌跡。
        Reset position, velocity, and trail.
        """
        self.pos = pos.copy()
        self.velocity = Vec2()
        self.orientation_deg = 0.0
        self.trail = [pos.copy()]
        self.roam_target = None
        self.roam_retarget_timer = 0.0
        self.roam_retarget_limit = 0.0
        self.just_bounced = False
        self.debug = {}

    def forward(self) -> Vec2:
        """
        取得目前前進方向。
        Get the current forward direction.
        """
        if self.velocity.length_squared() > 1e-6:
            return self.velocity.normalize()
        angle = math.radians(self.orientation_deg)
        return Vec2(math.cos(angle), math.sin(angle))

    def add_trail_point(self) -> None:
        """
        用固定最小距離更新軌跡。
        Update trail with minimum-distance sampling.
        """
        if not self.trail:
            self.trail.append(self.pos.copy())
            return
        if (self.pos - self.trail[-1]).length() >= self.trail_min_distance:
            self.trail.append(self.pos.copy())
        if len(self.trail) > self.trail_max_points:
            self.trail = self.trail[-self.trail_max_points:]

    def apply_kinematic(self, desired_velocity: Vec2, dt: float) -> None:
        """
        套用 kinematic 更新。
        Apply kinematic motion.
        """
        self.velocity = clamp_length(desired_velocity, self.max_speed)
        self.pos = self.pos + self.velocity * dt
        if self.velocity.length_squared() > 1e-6:
            self.orientation_deg = self.velocity.as_polar()[1]
        self.add_trail_point()

    def apply_steering(self, acceleration: Vec2, dt: float) -> None:
        """
        套用 steering 更新。
        Apply steering motion.
        """
        acceleration = clamp_length(acceleration, self.max_accel)
        self.velocity = self.velocity + acceleration * dt
        self.velocity = clamp_length(self.velocity, self.max_speed)
        self.pos = self.pos + self.velocity * dt
        if self.velocity.length_squared() > 1e-6:
            self.orientation_deg = self.velocity.as_polar()[1]
        self.add_trail_point()

    def keep_in_bounds(self, width: int, height: int, bounce: bool = False) -> None:
        """
        把 agent 限制在畫面內。
        Keep the agent inside the screen.
        """
        hit_x = False
        hit_y = False
        if self.pos.x < WORLD_MARGIN:
            self.pos.x = WORLD_MARGIN
            hit_x = True
        elif self.pos.x > width - WORLD_MARGIN:
            self.pos.x = width - WORLD_MARGIN
            hit_x = True
        if self.pos.y < WORLD_MARGIN:
            self.pos.y = WORLD_MARGIN
            hit_y = True
        elif self.pos.y > height - WORLD_MARGIN:
            self.pos.y = height - WORLD_MARGIN
            hit_y = True

        if bounce:
            if hit_x:
                self.velocity.x *= -0.8
            if hit_y:
                self.velocity.y *= -0.8
            if self.velocity.length_squared() > 1e-6:
                self.orientation_deg = self.velocity.as_polar()[1]

        self.just_bounced = bounce and (hit_x or hit_y)
