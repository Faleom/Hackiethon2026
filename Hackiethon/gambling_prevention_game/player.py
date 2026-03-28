import math

from settings import MOVE_SPEED, PLAYER_RADIUS, ROT_SPEED
from world import is_wall


def create_player():
    return {"x": 1.5, "y": 1.5, "angle": 0.0}


def update_player(player, keys, world_data, dt):
    move_step = MOVE_SPEED * dt
    rot_step = ROT_SPEED * dt

    if keys["turn_left"]:
        player["angle"] -= rot_step
    if keys["turn_right"]:
        player["angle"] += rot_step

    sin_a = math.sin(player["angle"])
    cos_a = math.cos(player["angle"])

    dx = 0.0
    dy = 0.0

    if keys["forward"]:
        dx += cos_a * move_step
        dy += sin_a * move_step
    if keys["backward"]:
        dx -= cos_a * move_step
        dy -= sin_a * move_step
    if keys["left"]:
        dx += sin_a * move_step
        dy -= cos_a * move_step
    if keys["right"]:
        dx -= sin_a * move_step
        dy += cos_a * move_step

    move_with_collision(player, dx, dy, world_data)


def move_with_collision(player, dx, dy, world_data):
    next_x = player["x"] + dx
    next_y = player["y"] + dy

    if can_move_to(next_x, player["y"], world_data):
        player["x"] = next_x
    if can_move_to(player["x"], next_y, world_data):
        player["y"] = next_y


def can_move_to(x, y, world_data):
    points = [
        (x - PLAYER_RADIUS, y - PLAYER_RADIUS),
        (x + PLAYER_RADIUS, y - PLAYER_RADIUS),
        (x - PLAYER_RADIUS, y + PLAYER_RADIUS),
        (x + PLAYER_RADIUS, y + PLAYER_RADIUS),
    ]
    return all(not is_wall(world_data, px, py) for px, py in points)
