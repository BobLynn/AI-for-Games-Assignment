from vec2 import Vec2

def safe_normalize(vec: Vec2) -> Vec2:
    """
    安全做 normalize。
    Normalize safely.
    """
    if vec.length_squared() > 1e-9:
        return vec.normalize()
    return Vec2()

def clamp_length(vec: Vec2, max_length: float) -> Vec2:
    """
    限制向量長度。
    Clamp vector length.
    """
    if vec.length_squared() > max_length * max_length and vec.length_squared() > 0:
        return vec.normalize() * max_length
    return vec.copy()

def distance_point_to_segment(point: Vec2, start: Vec2, end: Vec2):
    """
    算點到線段的距離。
    Measure point-to-segment distance.
    """
    segment = end - start
    seg_len_sq = segment.length_squared()
    if seg_len_sq <= 1e-9:
        return (point - start).length(), start.copy(), 0.0
    t = (point - start).dot(segment) / seg_len_sq
    t = max(0.0, min(1.0, t))
    closest = start + segment * t
    distance = (point - closest).length()
    return distance, closest, t
