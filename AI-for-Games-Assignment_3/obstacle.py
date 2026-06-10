from vec2 import Vec2

class RectObstacle:
    """矩形牆壁/障礙物，同時提供碰撞、視線遮擋與繪圖所需的方法。"""

    def __init__(self, x, y, w, h):
        self.x = float(x)
        self.y = float(y)
        self.w = float(w)
        self.h = float(h)

    def contains(self, p):
        """檢查點 p 是否在矩形內。"""
        return self.x <= p.x <= self.x + self.w and self.y <= p.y <= self.y + self.h

    def inflate_contains(self, p, margin):
        """把矩形往外膨脹 margin 後再檢查，讓角色不會貼牆太近。"""
        return (self.x - margin <= p.x <= self.x + self.w + margin and
                self.y - margin <= p.y <= self.y + self.h + margin)

    def center(self):
        return Vec2(self.x + self.w * 0.5, self.y + self.h * 0.5)

    def draw(self, pygame, surface, color):
        pygame.draw.rect(surface, color, (self.x, self.y, self.w, self.h))
