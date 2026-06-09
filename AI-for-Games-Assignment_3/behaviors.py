from vec2 import Vec2
from settings import MAX_ACCEL, MAX_SPEED, ARRIVE_RADIUS, SLOW_RADIUS


def seek(agent, target, max_accel=MAX_ACCEL, max_speed=MAX_SPEED):
    desired = (target - agent.position).normalized() * max_speed
    steering = desired - agent.velocity
    return steering.clamp_length(max_accel)


def arrive(agent, target, max_accel=MAX_ACCEL, max_speed=MAX_SPEED,
           arrive_radius=ARRIVE_RADIUS, slow_radius=SLOW_RADIUS):
    to_target = target - agent.position
    distance = to_target.length()
    if distance < arrive_radius:
        return agent.velocity * -1.0
    target_speed = max_speed
    if distance < slow_radius:
        target_speed = max_speed * distance / slow_radius
    desired = to_target.normalized() * target_speed
    steering = desired - agent.velocity
    return steering.clamp_length(max_accel)


def avoid_rectangles(agent, obstacles, lookahead=42.0, side_weight=1.0):
    if agent.velocity.length() < 1e-4:
        forward = Vec2(1, 0)
    else:
        forward = agent.velocity.normalized()
    probe = agent.position + forward * lookahead
    total = Vec2()
    for obs in obstacles:
        if obs.inflate_contains(probe, 10.0) or obs.inflate_contains(agent.position, 4.0):
            away = (probe - obs.center()).normalized()
            total += away * MAX_ACCEL * side_weight
    return total.clamp_length(MAX_ACCEL)


def blend(*weighted_vectors):
    out = Vec2()
    for vec, weight in weighted_vectors:
        out += vec * weight
    return out.clamp_length(MAX_ACCEL)
