import math

import pygame

from settings import (
    FLOOR_COLOR,
    FOV,
    HALF_FOV,
    HALF_HEIGHT,
    MAX_DEPTH,
    NUM_RAYS,
    RAY_STEP,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SKY_COLOR,
    WALL_BASE,
)
from world import is_wall, normalize_angle


def render_scene(screen, player, world_data):
    screen.fill(SKY_COLOR)
    pygame.draw.rect(screen, FLOOR_COLOR, (0, HALF_HEIGHT, SCREEN_WIDTH, HALF_HEIGHT))
    depth_buffer = draw_walls(screen, player, world_data)
    draw_interactables(screen, player, world_data, depth_buffer)


def draw_walls(screen, player, world_data):
    px = player["x"]
    py = player["y"]
    start_angle = player["angle"] - HALF_FOV
    column_width = SCREEN_WIDTH / NUM_RAYS
    depth_buffer = []

    for ray in range(NUM_RAYS):
        ray_angle = start_angle + (ray / NUM_RAYS) * FOV
        depth = cast_single_ray(px, py, ray_angle, world_data)
        corrected_depth = max(depth * math.cos(ray_angle - player["angle"]), 0.0001)
        depth_buffer.append(corrected_depth)

        wall_height = min(int((SCREEN_HEIGHT * 0.9) / corrected_depth), SCREEN_HEIGHT)
        shade = max(30, 255 - int(corrected_depth * 18))
        color = (
            min(WALL_BASE[0], shade),
            min(WALL_BASE[1], shade),
            min(WALL_BASE[2], shade + 10),
        )
        x = int(ray * column_width)
        y = HALF_HEIGHT - wall_height // 2
        pygame.draw.rect(screen, color, (x, y, int(column_width) + 1, wall_height))

    return depth_buffer


def cast_single_ray(px, py, angle, world_data):
    sin_a = math.sin(angle)
    cos_a = math.cos(angle)
    depth = 0.0

    while depth < MAX_DEPTH:
        depth += RAY_STEP
        target_x = px + cos_a * depth
        target_y = py + sin_a * depth
        if is_wall(world_data, target_x, target_y):
            return depth
    return MAX_DEPTH


def draw_interactables(screen, player, world_data, depth_buffer):
    px = player["x"]
    py = player["y"]
    angle = player["angle"]
    fov_unit = SCREEN_WIDTH / FOV

    sprites = []
    for item in world_data["interactables"]:
        dx = item["x"] - px
        dy = item["y"] - py
        distance = (dx * dx + dy * dy) ** 0.5
        sprite_angle = normalize_angle(math.atan2(dy, dx) - angle)
        if abs(sprite_angle) > HALF_FOV + 0.25:
            continue
        if distance <= 0.2:
            continue
        sprites.append((distance, sprite_angle, item))

    for distance, sprite_angle, item in sorted(sprites, reverse=True):
        screen_x = int((sprite_angle + HALF_FOV) * fov_unit)
        ray_index = max(0, min(NUM_RAYS - 1, int(screen_x / SCREEN_WIDTH * NUM_RAYS)))
        if distance >= depth_buffer[ray_index]:
            continue

        sprite_size = max(14, int((SCREEN_HEIGHT * 0.55) / distance))
        sprite_height = sprite_size
        sprite_width = max(10, sprite_size // 2)
        x = screen_x - sprite_width // 2
        y = HALF_HEIGHT - sprite_height // 2

        pygame.draw.rect(screen, item["color"], (x, y, sprite_width, sprite_height), border_radius=5)
        pygame.draw.rect(screen, (255, 255, 255), (x, y, sprite_width, sprite_height), 2, border_radius=5)
