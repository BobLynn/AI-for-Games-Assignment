from simulation import Simulation

DT = 1.0 / 60.0
TIME_LIMIT = 20.0

def run_case(scenario_index: int, mode: str):
    """
    跑單一測試案例。
    Run one test case.
    """
    sim = Simulation()
    sim.load_scenario(scenario_index, keep_mode=False)
    sim.mode = mode

    steps = int(TIME_LIMIT / DT)
    for _ in range(steps):
        sim.update(DT)
        if sim.metrics.success and scenario_index != 4:
            break

    m = sim.metrics
    return {
        'scenario': scenario_index,
        'mode': mode,
        'time': round(m.success_time if m.success_time is not None else m.elapsed_time, 2),
        'path_length': round(m.path_length, 1),
        'collisions': m.collision_count,
        'success': m.success,
    }

def main() -> None:
    """
    批次輸出幾個案例結果。
    Print several test results as CSV.
    """
    cases = [
        (1, 'kin_seek'),
        (1, 'kin_arrive'),
        (2, 'arrive'),
        (2, 'combined'),
        (3, 'pursue'),
        (3, 'roam_chase'),
        (4, 'combined'),
    ]

    print('scenario,mode,time,path_length,collisions,success')
    for scenario_index, mode in cases:
        result = run_case(scenario_index, mode)
        print(
            f"{result['scenario']},{result['mode']},{result['time']},"
            f"{result['path_length']},{result['collisions']},{result['success']}"
        )

if __name__ == '__main__':
    main()
