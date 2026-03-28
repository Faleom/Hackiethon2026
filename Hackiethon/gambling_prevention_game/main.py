import json
import os

import pygame

from events import apply_outcome, create_history_entry
from llm_agent import generate_scene, get_intervention, resolve_choice
from player import create_player, update_player
from raycast import render_scene
from settings import DATA_FILE, DEFAULT_STATS, FPS, SCREEN_HEIGHT, SCREEN_WIDTH
from ui import create_fonts, draw_event_panel, draw_hud
from world import get_nearby_interactable, load_world


def load_state():
    if DATA_FILE.exists():
        try:
            with DATA_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)
            stats = DEFAULT_STATS.copy()
            stats.update(data.get("stats", {}))
            history = data.get("history", [])
            if not isinstance(history, list):
                history = []
            status_text = str(data.get("status_text", ""))
            return stats, history[-8:], status_text
        except (json.JSONDecodeError, OSError):
            pass
    return DEFAULT_STATS.copy(), [], ""


def save_state(stats, history, status_text):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump({"stats": stats, "history": history[-8:], "status_text": status_text}, file, indent=2)


def get_input_state():
    pressed = pygame.key.get_pressed()
    return {
        "forward": pressed[pygame.K_w],
        "backward": pressed[pygame.K_s],
        "left": pressed[pygame.K_a],
        "right": pressed[pygame.K_d],
        "turn_left": pressed[pygame.K_LEFT],
        "turn_right": pressed[pygame.K_RIGHT],
    }


def top_up_money(stats):
    updated = stats.copy()
    added = min(50, max(0, 250 - updated["money"]))
    updated["money"] += added
    updated["stress"] = max(0, updated["stress"] - 2)
    updated["awareness"] = min(100, updated["awareness"] + 1)
    return updated, added


def handle_choice(key, current_scene, stats, history):
    mapping = {
        pygame.K_1: 0,
        pygame.K_2: 1,
        pygame.K_3: 2,
    }
    if key not in mapping:
        return current_scene, stats, history, None, None

    choice_index = mapping[key]
    if choice_index >= len(current_scene["choices"]):
        return current_scene, stats, history, None, None

    choice_text = current_scene["choices"][choice_index]
    outcome = resolve_choice(current_scene, choice_index, history, stats)
    updated_stats = apply_outcome(stats, outcome)
    history_entry = create_history_entry(current_scene, choice_text, outcome)
    updated_history = (history + [history_entry])[-8:]
    return None, updated_stats, updated_history, outcome["intervention_line"], outcome["result_text"]


def main():
    pygame.init()
    pygame.display.set_caption("Gambling Prevention Game")
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    fonts = create_fonts()

    world_data = load_world()
    player = create_player()
    stats, history, status_text = load_state()
    llm_message = get_intervention(history, stats)
    if not status_text:
        status_text = "Explore the room and test how different pressures shape decisions."
    current_scene = None
    running = True
    frame_limit = int(os.getenv("GAME_TEST_FRAMES", "0") or 0)
    frames = 0

    while running:
        dt = clock.tick(FPS) / 1000.0
        nearby = None if current_scene else get_nearby_interactable(player, world_data)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_t:
                    stats, added_money = top_up_money(stats)
                    llm_message = "Top up only what you can afford to protect."
                    if added_money > 0:
                        status_text = f"Wallet topped up by ${added_money}. Current money: ${stats['money']}."
                    else:
                        status_text = f"Wallet is already full at ${stats['money']}."
                elif current_scene:
                    current_scene, stats, history, new_message, new_status = handle_choice(
                        event.key, current_scene, stats, history
                    )
                    if new_message:
                        llm_message = new_message
                    if new_status:
                        status_text = new_status
                elif event.key == pygame.K_e and nearby:
                    current_scene = generate_scene(history, stats, nearby)
                    llm_message = current_scene["intervention_line"]
                    status_text = f"Active scene: {current_scene['title']} at {current_scene['location_label']}."

        if not current_scene:
            update_player(player, get_input_state(), world_data, dt)

        render_scene(screen, player, world_data)
        draw_hud(screen, fonts, stats, llm_message, status_text, nearby)
        if current_scene:
            draw_event_panel(screen, fonts, current_scene)

        pygame.display.flip()

        if frame_limit:
            frames += 1
            if frames >= frame_limit:
                running = False

    save_state(stats, history, status_text)
    pygame.quit()


if __name__ == "__main__":
    main()
