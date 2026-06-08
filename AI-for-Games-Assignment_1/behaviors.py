import math
import random

from vec2 import Vec2
from utils import clamp_length, distance_point_to_segment, safe_normalize

def kinematic_seek(agent, target_pos: Vec2) -> Vec2:
    """
    直接朝目標前進。
    Move straight toward the target.
    """
    return safe_normalize(target_pos - agent.pos) * agent.max_speed

def kinematic_arrive(agent, target_pos: Vec2, slow_radius: float = 140.0, stop_radius: float = 10.0) -> Vec2:
    """
    接近目標時減速。
    Slow down near the target.
    """
    to_target = target_pos - agent.pos
    distance = to_target.length()
    if distance <= stop_radius:
        return Vec2()
    target_speed = agent.max_speed
    if distance < slow_radius:
        target_speed = agent.max_speed * distance / slow_radius
    return safe_normalize(to_target) * target_speed

def steering_seek(agent, target_pos: Vec2) -> Vec2:
    """
    把速度差轉成加速度。
    Turn velocity difference into acceleration.
    """
    desired_velocity = safe_normalize(target_pos - agent.pos) * agent.max_speed
    return clamp_length(desired_velocity - agent.velocity, agent.max_accel)

def steering_arrive(agent, target_pos: Vec2, slow_radius: float = 170.0, stop_radius: float = 10.0) -> Vec2:
    """
    steering 版 arrive。
    Steering-based arrive.
    """
    to_target = target_pos - agent.pos
    distance = to_target.length()
    if distance <= stop_radius:
        return -agent.velocity * 4.0
    target_speed = agent.max_speed
    if distance < slow_radius:
        target_speed = agent.max_speed * distance / slow_radius
    desired_velocity = safe_normalize(to_target) * target_speed
    return clamp_length(desired_velocity - agent.velocity, agent.max_accel)

def pursue(agent, target_agent, max_prediction: float = 1.0) -> Vec2:
    """
    先預測再追。
    Predict first, then chase.
    """
    offset = target_agent.pos - agent.pos
    distance = offset.length()
    speed = max(agent.velocity.length(), 1.0)
    prediction = min(max_prediction, distance / speed)
    predicted_target = target_agent.pos + target_agent.velocity * prediction
    return steering_seek(agent, predicted_target)

def evade(agent, pursuer, max_prediction: float = 1.0) -> Vec2:
    """
    預測對方後逃離。
    Predict the pursuer and run away.
    """
    offset = pursuer.pos - agent.pos
    distance = offset.length()
    speed = max(agent.max_speed, 1.0)
    prediction = min(max_prediction, distance / speed)
    predicted_pursuer = pursuer.pos + pursuer.velocity * prediction
    desired_velocity = safe_normalize(agent.pos - predicted_pursuer) * agent.max_speed
    return clamp_length(desired_velocity - agent.velocity, agent.max_accel)

def wander(agent, dt: float) -> Vec2:
    """
    用隨機角度做 wander。
    Use random angle changes for wander.
    """
    circle_distance = 55.0
    circle_radius = 40.0
    jitter = 100.0
    agent.wander_angle += random.uniform(-1.0, 1.0) * jitter * dt
    circle_center = agent.pos + agent.forward() * circle_distance
    displacement = Vec2(circle_radius, 0).rotate(agent.wander_angle)
    return steering_seek(agent, circle_center + displacement)

def obstacle_avoidance(agent, obstacles):
    """
    用前視線做簡單避障。
    Simple obstacle avoidance with a look-ahead line.
    """
    speed_ratio = 0.0
    if agent.max_speed > 0:
        speed_ratio = min(1.0, agent.velocity.length() / agent.max_speed)

    # 速度越快，前視距離越長。 / Higher speed means a longer look-ahead.
    look_ahead = 70.0 + 90.0 * speed_ratio
    ahead = agent.pos + agent.forward() * look_ahead

    closest_obstacle = None
    closest_t = 999999.0
    closest_point = None

    for obstacle in obstacles:
        distance, point, t = distance_point_to_segment(obstacle.pos, agent.pos, ahead)
        expanded = obstacle.radius + agent.radius + 8.0
        if distance <= expanded and t < closest_t:
            closest_obstacle = obstacle
            closest_t = t
            closest_point = point

    debug = {
        'ahead': ahead,
        'hit_point': closest_point,
        'threat_id': closest_obstacle.obstacle_id if closest_obstacle else None,
    }

    if closest_obstacle is None or closest_point is None:
        return Vec2(), debug

    away = closest_point - closest_obstacle.pos
    if away.length_squared() < 1e-9:
        away = agent.forward().rotate(90)

    desired_velocity = safe_normalize(away) * agent.max_speed
    acceleration = desired_velocity - agent.velocity
    acceleration = acceleration + (-agent.velocity * 0.2)
    return clamp_length(acceleration, agent.max_accel), debug

def combined_arrive_and_avoid(agent, target_pos: Vec2, obstacles):
    """
    先避障，沒威脅再 arrive。
    Avoid first, otherwise use arrive.
    """
    avoid_accel, debug = obstacle_avoidance(agent, obstacles)
    if debug['threat_id'] is not None:
        return avoid_accel, debug
    return steering_arrive(agent, target_pos), debug

def roam_waypoint(agent, dt: float, width: int, height: int, margin: float, arrive_radius: float = 36.0):
    """
    在範圍內隨機抽取 waypoint 並用 arrive 移動；撞牆或到達附近會重新抽點。
    Randomly pick waypoints inside bounds and move with arrive; retarget on wall hit or near arrival.
    """
    agent.roam_retarget_timer += dt

    needs_target = agent.roam_target is None
    if not needs_target:
        to_target = agent.roam_target - agent.pos
        needs_target = needs_target or (to_target.length() <= arrive_radius) or bool(getattr(agent, 'just_bounced', False))

    if agent.roam_retarget_limit <= 1e-6:
        agent.roam_retarget_limit = random.uniform(1.2, 2.8)
    needs_target = needs_target or (agent.roam_retarget_timer >= agent.roam_retarget_limit)

    if needs_target:
        agent.roam_target = Vec2(
            random.uniform(margin, width - margin),
            random.uniform(margin, height - margin),
        )
        agent.roam_retarget_timer = 0.0
        agent.roam_retarget_limit = random.uniform(1.2, 2.8)

    accel = steering_arrive(agent, agent.roam_target, slow_radius=220.0, stop_radius=arrive_radius * 0.5)
    debug = {
        'roam_target': agent.roam_target.copy(),
    }
    return accel, debug

def roam_and_fov_chase(
    agent,
    target_agent,
    dt: float,
    width: int,
    height: int,
    margin: float,
    fov_deg: float = 60.0,
    view_distance: float = 260.0,
):
    """
    roam：在畫面範圍內抽取隨機 waypoint 移動；若目標落在前方扇形視角內，則改為追逐。
    Roam with wander; if the target is inside the forward FOV sector, chase it.
    """
    forward = agent.forward()
    half_fov = fov_deg * 0.5
    cos_threshold = math.cos(math.radians(half_fov))

    left_dir = forward.rotate(half_fov)
    right_dir = forward.rotate(-half_fov)

    to_target = target_agent.pos - agent.pos
    dist2 = to_target.length_squared()
    can_see = False
    if dist2 > 1e-9 and dist2 <= view_distance * view_distance:
        to_dir = to_target.normalize()
        can_see = forward.dot(to_dir) >= cos_threshold

    debug = {
        'fov_left': agent.pos + left_dir * view_distance,
        'fov_right': agent.pos + right_dir * view_distance,
        'fov_can_see': can_see,
        'fov_target': target_agent.pos.copy(),
        'mode': 'chase' if can_see else 'roam',
    }

    if can_see:
        return pursue(agent, target_agent), debug

    roam_accel, roam_debug = roam_waypoint(agent, dt, width=width, height=height, margin=margin)
    debug.update(roam_debug)
    return roam_accel, debug
