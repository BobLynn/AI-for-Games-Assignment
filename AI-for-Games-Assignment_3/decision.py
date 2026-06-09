import math
from dataclasses import dataclass
from settings import SEARCH_DURATION, INVESTIGATE_DURATION, ATTACK_RANGE

PATROL = "PATROL"
INVESTIGATE = "INVESTIGATE"
CHASE = "CHASE"
SEARCH = "SEARCH"
RETURN = "RETURN"
ATTACK = "ATTACK"

@dataclass
class Perception:
    sees_player: bool = False
    hears_noise: bool = False
    distance_to_player: float = 9999.0
    noise_position: object = None
    noise_strength: float = 0.0
    last_seen_position: object = None

class BaseDecision:
    def __init__(self):
        self.state = PATROL
        self.state_time = 0.0
        self.switch_count = 0
        self.last_action = PATROL

    def set_state(self, new_state):
        if new_state != self.state:
            self.state = new_state
            self.state_time = 0.0
            self.switch_count += 1

    def update(self, dt, perception, context):
        raise NotImplementedError

class FSMDecision(BaseDecision):
    """Transparent state machine used as the deterministic baseline."""
    def update(self, dt, perception, context):
        self.state_time += dt
        if perception.sees_player and perception.distance_to_player <= ATTACK_RANGE:
            self.set_state(ATTACK)
        elif perception.sees_player:
            self.set_state(CHASE)
        elif self.state == ATTACK and not perception.sees_player:
            self.set_state(SEARCH)
        elif self.state == CHASE and not perception.sees_player:
            self.set_state(SEARCH)
        elif self.state == PATROL and perception.hears_noise:
            self.set_state(INVESTIGATE)
        elif self.state == RETURN and perception.hears_noise:
            self.set_state(INVESTIGATE)
        elif self.state == INVESTIGATE:
            if context.get("arrived_at_goal", False) and self.state_time > INVESTIGATE_DURATION:
                self.set_state(SEARCH)
        elif self.state == SEARCH:
            if perception.hears_noise:
                self.set_state(INVESTIGATE)
            elif self.state_time > SEARCH_DURATION:
                self.set_state(RETURN)
        elif self.state == RETURN and context.get("returned_to_patrol", False):
            self.set_state(PATROL)
        self.last_action = self.state
        return self.state

class UtilityDecision(BaseDecision):
    """Utility selector. It uses scores and optional dynamic alertness adaptation."""
    def __init__(self, adaptive=True, chase_weight=1.0, investigate_weight=1.0,
                 switch_margin=8.0, min_state_time=0.6):
        super().__init__()
        self.adaptive = adaptive
        self.alertness = 0.25
        self.chase_weight = chase_weight
        self.investigate_weight = investigate_weight
        self.switch_margin = switch_margin
        self.min_state_time = min_state_time
        self.last_scores = {}

    def _update_alertness(self, dt, perception):
        from settings import ALERT_DECAY, ALERT_SOUND_GAIN, ALERT_VISIBLE_GAIN, ALERT_MAX
        if self.adaptive:
            if perception.sees_player:
                self.alertness += ALERT_VISIBLE_GAIN * dt
            if perception.hears_noise:
                self.alertness += ALERT_SOUND_GAIN * perception.noise_strength * dt
            self.alertness -= ALERT_DECAY * dt
        else:
            self.alertness = 0.35
        self.alertness = max(0.0, min(ALERT_MAX, self.alertness))

    def update(self, dt, perception, context):
        self.state_time += dt
        self._update_alertness(dt, perception)
        visible = 1.0 if perception.sees_player else 0.0
        hearing = perception.noise_strength if perception.hears_noise else 0.0
        dist_factor = max(0.0, 1.0 - perception.distance_to_player / 220.0)
        search_need = max(0.0, 1.0 - context.get("time_since_seen", 99.0) / SEARCH_DURATION)

        scores = {
            PATROL: 10.0 * (1.0 - self.alertness),
            INVESTIGATE: self.investigate_weight * (58.0 * hearing + 38.0 * self.alertness * hearing),
            CHASE: self.chase_weight * (85.0 * visible + 25.0 * dist_factor * visible + 20.0 * self.alertness * visible),
            ATTACK: 110.0 if perception.sees_player and perception.distance_to_player <= ATTACK_RANGE else 0.0,
            SEARCH: 32.0 * search_need + 18.0 * self.alertness if context.get("has_last_seen", False) else 0.0,
            RETURN: 14.0 if not perception.sees_player and not perception.hears_noise else 0.0,
        }
        if self.state in (CHASE, ATTACK) and not perception.sees_player:
            scores[SEARCH] += 25.0
        if self.state == INVESTIGATE and not context.get("arrived_at_goal", False):
            scores[INVESTIGATE] += 18.0
        if self.state == SEARCH and self.state_time < 2.0:
            scores[SEARCH] += 15.0
        if self.state == RETURN and not context.get("returned_to_patrol", False):
            scores[RETURN] += 18.0

        best_state = max(scores, key=scores.get)
        self.last_scores = scores
        # Hysteresis: do not switch unless the new score is clearly better.
        if self.state_time >= self.min_state_time:
            if scores[best_state] > scores.get(self.state, 0.0) + self.switch_margin:
                self.set_state(best_state)
        if context.get("returned_to_patrol", False) and self.state == RETURN:
            self.set_state(PATROL)
        self.last_action = self.state
        return self.state
