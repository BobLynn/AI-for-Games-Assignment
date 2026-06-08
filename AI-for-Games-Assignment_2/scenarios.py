from dataclasses import dataclass, field

from obstacle import Obstacle
from vec2 import Vec2

@dataclass
class Scenario:
    """
    儲存情境的初始資料。
    Store one scenario setup.
    """

    index: int
    name: str
    player_start: Vec2
    target_start: Vec2
    obstacles: list[Obstacle]
    default_mode: str
    moving_target: bool = False
    target_initial_velocity: Vec2 = field(default_factory=Vec2)
    description: str = ''

def build_scenario(index: int) -> Scenario:
    """
    依編號建立情境。
    Build a scenario by index.
    """
    if index == 1:
        return Scenario(
            index=1,
            name='Scenario 1: Open Space Goal Reaching',
            player_start=Vec2(120, 320),
            target_start=Vec2(820, 320),
            obstacles=[],
            default_mode='kin_arrive',
            description='Compare basic kinematic movement in an empty environment.',
        )

    if index == 2:
        return Scenario(
            index=2,
            name='Scenario 2: Obstacle Navigation',
            player_start=Vec2(110, 560),
            target_start=Vec2(840, 90),
            obstacles=[
                Obstacle(1, Vec2(300, 500), 55),
                Obstacle(2, Vec2(480, 350), 75),
                Obstacle(3, Vec2(700, 210), 65),
                Obstacle(4, Vec2(710, 520), 50),
            ],
            default_mode='combined',
            description='Static obstacle field for testing collision avoidance.',
        )

    if index == 3:
        return Scenario(
            index=3,
            name='Scenario 3: Moving Target',
            player_start=Vec2(160, 560),
            target_start=Vec2(780, 150),
            obstacles=[
                Obstacle(1, Vec2(300, 220), 45),
                Obstacle(2, Vec2(520, 430), 70),
                Obstacle(3, Vec2(740, 300), 60),
            ],
            default_mode='pursue',
            moving_target=True,
            target_initial_velocity=Vec2(-70, 55),
            description='The target moves, so the player must predict future position.',
        )

    return Scenario(
        index=4,
        name='Scenario 4: Failure Case (Narrow Gap)',
        player_start=Vec2(120, 320),
        target_start=Vec2(850, 320),
        obstacles=[
            Obstacle(1, Vec2(430, 245), 78),
            Obstacle(2, Vec2(430, 395), 78),
            Obstacle(3, Vec2(610, 245), 78),
            Obstacle(4, Vec2(610, 395), 78),
        ],
        default_mode='combined',
        description='A simple look-ahead avoid method often gets stuck or collides in a narrow passage.',
    )
