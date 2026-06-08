import math
from dataclasses import dataclass

@dataclass
class Vec2:
    """
    簡單的 2D 向量類別。
    Simple 2D vector helper.
    """

    x: float = 0.0
    y: float = 0.0

    def copy(self):
        return Vec2(self.x, self.y)

    def __add__(self, other):
        return Vec2(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Vec2(self.x - other.x, self.y - other.y)

    def __mul__(self, value: float):
        return Vec2(self.x * value, self.y * value)

    def __rmul__(self, value: float):
        return self.__mul__(value)

    def __truediv__(self, value: float):
        return Vec2(self.x / value, self.y / value)

    def __neg__(self):
        return Vec2(-self.x, -self.y)

    def __iter__(self):
        yield self.x
        yield self.y

    def tuple(self):
        return (self.x, self.y)

    def length_squared(self) -> float:
        """
        回傳向量長度的平方，避免不必要的開根號。
        Return the squared length to avoid unnecessary square roots.
        """
        return self.x * self.x + self.y * self.y

    def length(self) -> float:
        """
        回傳向量長度。
        Return the vector magnitude.
        """
        return math.sqrt(self.length_squared())

    def normalize(self):
        length = self.length()
        if length <= 1e-9:
            return Vec2()
        return self / length

    def dot(self, other) -> float:
        """
        計算兩個向量的內積。
        Compute the dot product of two vectors.
        """
        return self.x * other.x + self.y * other.y

    def rotate(self, angle_deg: float):
        radians = math.radians(angle_deg)
        cos_a = math.cos(radians)
        sin_a = math.sin(radians)
        return Vec2(
            self.x * cos_a - self.y * sin_a,
            self.x * sin_a + self.y * cos_a,
        )

    def as_polar(self):
        length = self.length()
        angle = math.degrees(math.atan2(self.y, self.x))
        return length, angle
