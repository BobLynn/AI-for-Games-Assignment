from dataclasses import dataclass

from vec2 import Vec2

@dataclass
class Obstacle:
    """
    簡單的圓形障礙物。
    Simple circular obstacle.
    """

    obstacle_id: int
    pos: Vec2
    radius: float
