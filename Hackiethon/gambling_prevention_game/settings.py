import math
from pathlib import Path

SCREEN_WIDTH = 960
SCREEN_HEIGHT = 600
HALF_WIDTH = SCREEN_WIDTH // 2
HALF_HEIGHT = SCREEN_HEIGHT // 2
FPS = 60

FOV = math.pi / 3
HALF_FOV = FOV / 2
NUM_RAYS = 240
MAX_DEPTH = 14
RAY_STEP = 0.02

MOVE_SPEED = 3.2
ROT_SPEED = 2.2
PLAYER_RADIUS = 0.18
INTERACT_DISTANCE = 1.6

SKY_COLOR = (26, 36, 58)
FLOOR_COLOR = (39, 32, 26)
WALL_BASE = (180, 185, 205)
TEXT_COLOR = (245, 245, 245)
ACCENT_COLOR = (118, 214, 255)
WARNING_COLOR = (255, 187, 92)
PANEL_COLOR = (16, 18, 24)
PANEL_ALPHA = 220

ROOT_DIR = Path(__file__).resolve().parent
DATA_FILE = ROOT_DIR / "data" / "player_state.json"

DEFAULT_STATS = {
    "money": 120,
    "stress": 30,
    "urge": 35,
    "self_control": 60,
    "awareness": 50,
}

MAP_LAYOUT = [
    "############",
    "#....L.....#",
    "#.####..##.#",
    "#......P...#",
    "#..##......#",
    "#......##..#",
    "#...J......#",
    "#......#...#",
    "#..........#",
    "############",
]
