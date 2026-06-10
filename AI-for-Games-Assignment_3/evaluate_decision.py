import csv
from simulation import StealthDecisionSimulation


def run_case(label, decision_mode, adaptive=True, chase_weight=1.0, investigate_weight=1.0, duration=60.0, dt=0.1):
    """執行單一實驗條件，回傳該條件下的指標列。"""
    sim = StealthDecisionSimulation(decision_mode=decision_mode, adaptive=adaptive,
                                    chase_weight=chase_weight, investigate_weight=investigate_weight,
                                    scripted=True)
    steps = int(duration / dt)
    for _ in range(steps):
        sim.step(dt)
        if sim.caught:
            # 玩家被抓到後就提前結束，避免後續時間稀釋 first_detection 等指標。
            break
    row = sim.metrics()
    row["case"] = label
    row["adaptive"] = int(adaptive)
    row["chase_weight"] = chase_weight
    row["investigate_weight"] = investigate_weight
    return row


def main():
    """批次比較 FSM、Utility adaptive/static，以及不同 Utility 權重的效果。"""
    cases = [
        ("E1_FSM_baseline", "fsm", True, 1.0, 1.0),
        ("E1_Utility_baseline", "utility", True, 1.0, 1.0),
        ("E2_Utility_static_alertness", "utility", False, 1.0, 1.0),
        ("E2_Utility_dynamic_alertness", "utility", True, 1.0, 1.0),
        ("E3_Utility_low_chase", "utility", True, 0.75, 1.0),
        ("E3_Utility_high_chase", "utility", True, 1.45, 1.0),
        ("E3_Utility_high_investigate", "utility", True, 1.0, 1.60),
    ]
    rows = [run_case(*c) for c in cases]
    fieldnames = ["case", "mode", "adaptive", "chase_weight", "investigate_weight", "time", "caught",
                  "first_detection_time", "detections", "investigations", "state_switches", "replans", "alertness", "final_state"]
    # 輸出 CSV 方便放進報告或用試算表比較不同決策架構的表現。
    with open("decision_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    writer = csv.DictWriter(__import__("sys").stdout, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
