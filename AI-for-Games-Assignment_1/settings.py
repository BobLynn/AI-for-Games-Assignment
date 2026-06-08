"""
專案共用設定。
Shared settings.
"""

WIDTH = 960
HEIGHT = 640
FPS = 60
WORLD_MARGIN = 20

BACKGROUND = (28, 28, 34)
TEXT = (235, 235, 235)
SUBTEXT = (180, 180, 180)
GRID = (45, 45, 55)
PLAYER_COLOR = (80, 170, 255)
TARGET_COLOR = (255, 180, 80)
OBSTACLE_COLOR = (150, 150, 150)
ALERT_COLOR = (255, 90, 90)
SUCCESS_COLOR = (90, 210, 120)

MODE_LABELS = {
    'kin_seek': 'Kinematic Seek',
    'kin_arrive': 'Kinematic Arrive',
    'seek': 'Steering Seek',
    'arrive': 'Steering Arrive',
    'pursue': 'Pursue',
    'evade': 'Evade',
    'combined': 'Combined (Arrive + Avoid)',
    'roam_chase': 'Roam + FOV Chase',
}
