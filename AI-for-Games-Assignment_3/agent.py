import math
from collections import deque
from vec2 import Vec2
from settings import MAX_SPEED, MAX_ACCEL

class Agent:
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
        self.acceleration = self.acceleration.clamp_length(self.max_accel)
        self.velocity = (self.velocity + self.acceleration * dt).clamp_length(self.max_speed)
        self.position = self.position + self.velocity * dt
        if self.velocity.length() > 1e-3:
            self.orientation = math.atan2(self.velocity.y, self.velocity.x)
        self._trail_accum += self.velocity.length() * dt
        if self._trail_accum > 10.0:
            self.trail.append(self.position.copy())
            self._trail_accum = 0.0

    def stop(self):
        self.velocity = Vec2()
        self.acceleration = Vec2()

    def draw(self, pygame, surface, color):
        points = []
        facing = Vec2(math.cos(self.orientation), math.sin(self.orientation))
        side = Vec2(-facing.y, facing.x)
        points.append((self.position + facing * (self.radius * 1.5)).as_tuple())
        points.append((self.position - facing * self.radius + side * self.radius).as_tuple())
        points.append((self.position - facing * self.radius - side * self.radius).as_tuple())
        pygame.draw.polygon(surface, color, points)
