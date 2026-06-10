import math

class Vec2:
    """簡單的 2D 向量類別，用來統一處理位置、速度、加速度與方向。"""

    # 使用 __slots__ 可以限制只存 x/y，讓大量向量運算時物件較輕量。
    __slots__ = ("x", "y")

    def __init__(self, x=0.0, y=0.0):
        self.x = float(x)
        self.y = float(y)

    def copy(self):
        return Vec2(self.x, self.y)

    def __add__(self, other):
        return Vec2(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Vec2(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar):
        return Vec2(self.x * scalar, self.y * scalar)

    __rmul__ = __mul__

    def __truediv__(self, scalar):
        if scalar == 0:
            return Vec2()
        return Vec2(self.x / scalar, self.y / scalar)

    def length(self):
        return math.hypot(self.x, self.y)

    def length_sq(self):
        return self.x * self.x + self.y * self.y

    def normalized(self):
        """回傳長度為 1 的方向向量；零向量則維持零，避免除以 0。"""
        l = self.length()
        if l <= 1e-8:
            return Vec2()
        return self / l

    def clamp_length(self, max_length):
        """把向量長度限制在 max_length 以內，常用於速度/加速度上限。"""
        l = self.length()
        if l > max_length and l > 1e-8:
            return self * (max_length / l)
        return self.copy()

    def distance_to(self, other):
        return (self - other).length()

    def as_tuple(self):
        return (self.x, self.y)

    def __repr__(self):
        return f"Vec2({self.x:.2f}, {self.y:.2f})"


def lerp(a, b, t):
    """線性插值：t=0 得到 a，t=1 得到 b，中間值會落在 a 與 b 之間。"""
    return a + (b - a) * t
