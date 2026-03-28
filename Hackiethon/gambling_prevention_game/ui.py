import pygame

from settings import ACCENT_COLOR, PANEL_ALPHA, PANEL_COLOR, SCREEN_HEIGHT, SCREEN_WIDTH, TEXT_COLOR, WARNING_COLOR


def create_fonts():
    return {
        "small": pygame.font.SysFont("arial", 20),
        "medium": pygame.font.SysFont("arial", 26),
        "large": pygame.font.SysFont("arial", 34, bold=True),
    }


def draw_hud(screen, fonts, stats, llm_message, status_text, nearby):
    panel = pygame.Surface((SCREEN_WIDTH, 168), pygame.SRCALPHA)
    panel.fill((*PANEL_COLOR, PANEL_ALPHA))
    screen.blit(panel, (0, SCREEN_HEIGHT - 168))

    draw_text(screen, fonts["medium"], "Stats", 18, SCREEN_HEIGHT - 160, ACCENT_COLOR)
    stats_line = (
        f"Money: ${stats['money']}   Stress: {stats['stress']}   Urge: {stats['urge']}   "
        f"Self-control: {stats['self_control']}   Awareness: {stats['awareness']}"
    )
    draw_text(screen, fonts["small"], stats_line, 18, SCREEN_HEIGHT - 127, TEXT_COLOR)

    prompt = "Move with WASD, turn with arrows, press E near a marker, press T to top up."
    draw_text(screen, fonts["small"], prompt, 18, SCREEN_HEIGHT - 98, (210, 215, 225))

    llm_color = WARNING_COLOR if stats["urge"] > 65 or stats["stress"] > 65 else ACCENT_COLOR
    draw_text(screen, fonts["small"], f"Intervention: {llm_message}", 18, SCREEN_HEIGHT - 69, llm_color)

    for index, line in enumerate(wrap_text(f"Latest: {status_text}", 78)[:2]):
        draw_text(screen, fonts["small"], line, 18, SCREEN_HEIGHT - 40 + index * 20, TEXT_COLOR)

    if nearby:
        draw_text(screen, fonts["small"], f"Nearby: {nearby['label']} [E]", SCREEN_WIDTH - 315, 18, WARNING_COLOR)

    draw_crosshair(screen)


def draw_event_panel(screen, fonts, event_data):
    width = SCREEN_WIDTH - 140
    height = 280
    left = 70
    top = 80

    panel = pygame.Surface((width, height), pygame.SRCALPHA)
    panel.fill((*PANEL_COLOR, 238))
    screen.blit(panel, (left, top))
    pygame.draw.rect(screen, ACCENT_COLOR, (left, top, width, height), 2, border_radius=8)

    draw_text(screen, fonts["large"], event_data["title"], left + 24, top + 20, TEXT_COLOR)

    for line_index, line in enumerate(wrap_text(event_data["text"], 60)):
        draw_text(screen, fonts["medium"], line, left + 24, top + 72 + line_index * 30, (225, 225, 230))

    choice_top = top + 142
    for index, choice in enumerate(event_data["choices"]):
        draw_text(screen, fonts["small"], f"{index + 1}. {choice}", left + 28, choice_top + index * 36, WARNING_COLOR)

    draw_text(screen, fonts["small"], "Press 1, 2, or 3 to choose.", left + 24, top + height - 36, ACCENT_COLOR)


def wrap_text(text, words_per_line):
    words = text.split()
    lines = []
    current = []
    for word in words:
        if len(" ".join(current + [word])) > words_per_line:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    return lines


def draw_text(screen, font, text, x, y, color):
    screen.blit(font.render(text, True, color), (x, y))


def draw_crosshair(screen):
    center_x = SCREEN_WIDTH // 2
    center_y = SCREEN_HEIGHT // 2
    pygame.draw.line(screen, TEXT_COLOR, (center_x - 10, center_y), (center_x + 10, center_y), 2)
    pygame.draw.line(screen, TEXT_COLOR, (center_x, center_y - 10), (center_x, center_y + 10), 2)
