from vec2 import Vec2
from settings import MAX_ACCEL, MAX_SPEED, ARRIVE_RADIUS, SLOW_RADIUS


def seek(agent, target, max_accel=MAX_ACCEL, max_speed=MAX_SPEED):
    """Seek 會讓 agent 盡量朝目標全速前進，適合追逐但不會主動減速。"""
    desired = (target - agent.position).normalized() * max_speed
    # steering force = 期望速度 - 目前速度，代表要施加多少加速度才能轉向目標。
    steering = desired - agent.velocity
    return steering.clamp_length(max_accel)


def arrive(agent, target, max_accel=MAX_ACCEL, max_speed=MAX_SPEED,
           arrive_radius=ARRIVE_RADIUS, slow_radius=SLOW_RADIUS):
    """Arrive 是會減速的 Seek；越接近目標速度越慢，避免衝過頭。"""
    to_target = target - agent.position
    distance = to_target.length()
    if distance < arrive_radius:
        # 已經非常接近目標時，回傳反向加速度讓角色煞車。
        return agent.velocity * -1.0
    target_speed = max_speed
    if distance < slow_radius:
        # 進入 slow_radius 後用距離比例縮小速度，形成平滑抵達效果。
        target_speed = max_speed * distance / slow_radius
    desired = to_target.normalized() * target_speed
    steering = desired - agent.velocity
    return steering.clamp_length(max_accel)


def avoid_rectangles(agent, obstacles, lookahead=42.0, side_weight=1.0):
    """用前方探針偵測牆壁，若快撞到矩形障礙物就產生遠離障礙的力。"""
    if agent.velocity.length() < 1e-4:
        forward = Vec2(1, 0)
    else:
        forward = agent.velocity.normalized()
    # probe 是角色前方一小段距離的採樣點，比只檢查目前位置更能提前閃避。
    probe = agent.position + forward * lookahead
    total = Vec2()
    for obs in obstacles:
        if obs.inflate_contains(probe, 10.0) or obs.inflate_contains(agent.position, 4.0):
            away = (probe - obs.center()).normalized()
            total += away * MAX_ACCEL * side_weight
    return total.clamp_length(MAX_ACCEL)


def blend(*weighted_vectors):
    """把多個 steering force 依權重相加，再限制總加速度，常用於路徑跟隨 + 避障。"""
    out = Vec2()
    for vec, weight in weighted_vectors:
        out += vec * weight
    return out.clamp_length(MAX_ACCEL)
