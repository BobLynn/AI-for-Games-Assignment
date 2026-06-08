from dataclasses import dataclass, field

from vec2 import Vec2

@dataclass
class Metrics:
    """
    記錄這次模擬的結果。
    Store metrics for one run.
    """

    elapsed_time: float = 0.0
    path_length: float = 0.0
    collision_count: int = 0
    success: bool = False
    success_time: float | None = None
    _last_pos: Vec2 = field(default_factory=Vec2)
    _active_contacts: set[int] = field(default_factory=set)

    def reset(self, start_pos: Vec2) -> None:
        """
        重設量測資料。
        Reset the metrics.
        """
        self.elapsed_time = 0.0
        self.path_length = 0.0
        self.collision_count = 0
        self.success = False
        self.success_time = None
        self._last_pos = start_pos.copy()
        self._active_contacts = set()

    def update(self, agent, obstacles, dt: float, success_now: bool) -> None:
        """
        更新時間、路徑和碰撞。
        Update time, path, and collisions.
        """
        self.elapsed_time += dt
        self.path_length += (agent.pos - self._last_pos).length()
        self._last_pos = agent.pos.copy()

        current_contacts = set()
        for obstacle in obstacles:
            if (agent.pos - obstacle.pos).length() <= agent.radius + obstacle.radius:
                current_contacts.add(obstacle.obstacle_id)

        # 只算新的碰撞，避免重複累加。 / Count only new contacts.
        self.collision_count += len(current_contacts - self._active_contacts)
        self._active_contacts = current_contacts

        if success_now and not self.success:
            self.success = True
            self.success_time = self.elapsed_time
