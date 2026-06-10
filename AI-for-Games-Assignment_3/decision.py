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
    """守衛每一幀接收到的感知資料，Decision 只依賴這個摘要做判斷。"""

    sees_player: bool = False
    hears_noise: bool = False
    distance_to_player: float = 9999.0
    noise_position: object = None
    noise_strength: float = 0.0
    last_seen_position: object = None

class BaseDecision:
    """FSM 與 Utility 共用的基底，負責追蹤目前狀態與狀態切換次數。"""

    def __init__(self):
        self.state = PATROL
        self.state_time = 0.0
        self.switch_count = 0
        self.last_action = PATROL

    def set_state(self, new_state):
        """統一處理狀態切換：重設狀態時間，並累加 switch_count 供實驗評估。"""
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
        # FSM 使用固定優先順序的 if/elif 規則；越前面的條件優先權越高。
        # 例如看到玩家且距離夠近時一定先 ATTACK，不會被噪音或巡邏規則蓋掉。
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
                # 到達聲音來源後不會立刻離開，會停留一段時間再進入 SEARCH。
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
        """更新動態警戒值：視覺與聽覺事件會提高警戒，沒有刺激時自然衰退。"""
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
        # 把感知資料轉成 0~1 左右的 feature，方便後面計算每個行為的 utility score。
        visible = 1.0 if perception.sees_player else 0.0
        hearing = perception.noise_strength if perception.hears_noise else 0.0
        dist_factor = max(0.0, 1.0 - perception.distance_to_player / 220.0)
        search_need = max(0.0, 1.0 - context.get("time_since_seen", 99.0) / SEARCH_DURATION)

        # 每個狀態都有一個分數。分數越高，代表目前情境下越適合採取該行為。
        # chase_weight / investigate_weight 是實驗用參數，可觀察權重改變後決策是否更激進。
        scores = {
            PATROL: 10.0 * (1.0 - self.alertness),
            INVESTIGATE: self.investigate_weight * (58.0 * hearing + 38.0 * self.alertness * hearing),
            CHASE: self.chase_weight * (85.0 * visible + 25.0 * dist_factor * visible + 20.0 * self.alertness * visible),
            ATTACK: 110.0 if perception.sees_player and perception.distance_to_player <= ATTACK_RANGE else 0.0,
            SEARCH: 32.0 * search_need + 18.0 * self.alertness if context.get("has_last_seen", False) else 0.0,
            RETURN: 14.0 if not perception.sees_player and not perception.hears_noise else 0.0,
        }
        # 以下是狀態慣性/情境補分，避免 Utility AI 每幀因小分數差異而來回跳動。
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
        # Hysteresis（遲滯）：新狀態必須明顯比目前狀態高，且至少停留 min_state_time 才切換。
        # 這讓 Utility AI 的行為比較穩定，不會因為分數微小波動頻繁換狀態。
        if self.state_time >= self.min_state_time:
            if scores[best_state] > scores.get(self.state, 0.0) + self.switch_margin:
                self.set_state(best_state)
        if context.get("returned_to_patrol", False) and self.state == RETURN:
            self.set_state(PATROL)
        self.last_action = self.state
        return self.state
