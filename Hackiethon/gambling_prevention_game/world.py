import math

from settings import INTERACT_DISTANCE, MAP_LAYOUT

INTERACTABLE_INFO = {
    "L": {
        "risk_type": "loss_chasing",
        "location_type": "betting_terminal",
        "label": "Flashing betting terminal",
        "scene_hint": "The player just saw a near miss and feels pulled to recover losses.",
        "color": (220, 90, 90),
    },
    "P": {
        "risk_type": "peer_pressure",
        "location_type": "card_table_crowd",
        "label": "Crowd by the card table",
        "scene_hint": "Friends are pushing the player to join for social reasons.",
        "color": (90, 220, 140),
    },
    "J": {
        "risk_type": "just_one_more",
        "location_type": "late_night_machine",
        "label": "Late-night jackpot machine",
        "scene_hint": "The room is quiet and the player is tempted to keep going anyway.",
        "color": (240, 210, 90),
    },
}


def load_world():
    walls = set()
    interactables = []

    for y, row in enumerate(MAP_LAYOUT):
        for x, tile in enumerate(row):
            if tile == "#":
                walls.add((x, y))
            elif tile in INTERACTABLE_INFO:
                info = INTERACTABLE_INFO[tile]
                interactables.append(
                    {
                        "x": x + 0.5,
                        "y": y + 0.5,
                        "tile": tile,
                        "risk_type": info["risk_type"],
                        "location_type": info["location_type"],
                        "label": info["label"],
                        "scene_hint": info["scene_hint"],
                        "color": info["color"],
                    }
                )

    return {
        "grid": MAP_LAYOUT,
        "width": len(MAP_LAYOUT[0]),
        "height": len(MAP_LAYOUT),
        "walls": walls,
        "interactables": interactables,
    }


def is_wall(world_data, x, y):
    cell_x = int(x)
    cell_y = int(y)
    if cell_x < 0 or cell_y < 0:
        return True
    if cell_x >= world_data["width"] or cell_y >= world_data["height"]:
        return True
    return (cell_x, cell_y) in world_data["walls"]


def get_nearby_interactable(player, world_data, max_distance=INTERACT_DISTANCE):
    px = player["x"]
    py = player["y"]
    best_match = None
    best_distance = max_distance

    for item in world_data["interactables"]:
        dx = item["x"] - px
        dy = item["y"] - py
        distance = (dx * dx + dy * dy) ** 0.5
        if distance > best_distance:
            continue

        direction = abs(normalize_angle(math.atan2(dy, dx) - player["angle"]))
        if direction < 0.75:
            best_distance = distance
            best_match = item

    return best_match


def normalize_angle(angle):
    while angle > math.pi:
        angle -= math.tau
    while angle < -math.pi:
        angle += math.tau
    return angle
