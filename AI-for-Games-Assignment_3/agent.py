import math
from collections import deque
from vec2 import Vec2
from settings import MAX_SPEED, MAX_ACCEL

class Agent:
    """遊戲中的可移動角色，保存物理狀態並負責依加速度更新位置。"""

    def __init__(self, position, radius=10.0, max_speed=MAX_SPEED, max_accel=MAX_ACCEL):
        self.position = position.copy()
        self.velocity = Vec2()
        self.acceleration = Vec2()
        self.orientation = 0.0
        self.radius = radius
        self.max_speed = max_speed
        self.max_accel = max_accel
        self.trail = deque(maxlen=220)
        self._trail_accum = 0.0

    def update(self, dt):
        """使用簡化版 kinematics：acceleration -> velocity -> position。"""
        # 先限制加速度，再限制速度，確保 steering behavior 不會產生不合理的瞬移。
        self.acceleration = self.acceleration.clamp_length(self.max_accel)
        self.velocity = (self.velocity + self.acceleration * dt).clamp_length(self.max_speed)
        self.position = self.position + self.velocity * dt
        if self.velocity.length() > 1e-3:
            # orientation 用弧度表示，繪圖與視錐都會依照這個方向。
            self.orientation = math.atan2(self.velocity.y, self.velocity.x)
        self._trail_accum += self.velocity.length() * dt
        if self._trail_accum > 10.0:
            # 每移動一小段距離才記錄 trail，避免每幀都存造成線太密。
            self.trail.append(self.position.copy())
            self._trail_accum = 0.0

    def stop(self):
        """攻擊/抓到玩家時會清空速度與加速度，讓守衛停在原地。"""
        self.velocity = Vec2()
        self.acceleration = Vec2()

    def draw(self, pygame, surface, color):
        """用三角形畫出角色，三角形尖端代表目前朝向。"""
        points = []
        facing = Vec2(math.cos(self.orientation), math.sin(self.orientation))
        side = Vec2(-facing.y, facing.x)
        points.append((self.position + facing * (self.radius * 1.5)).as_tuple())
        points.append((self.position - facing * self.radius + side * self.radius).as_tuple())
        points.append((self.position - facing * self.radius - side * self.radius).as_tuple())
        pygame.draw.polygon(surface, color, points)
