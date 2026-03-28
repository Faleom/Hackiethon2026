RISK_TYPES = ("loss_chasing", "peer_pressure", "just_one_more")
STAT_KEYS = ("money", "stress", "urge", "self_control", "awareness")

FALLBACK_SCENES = {
    "loss_chasing": {
        "title": "Loss Chasing",
        "text": "A betting terminal flashes near-miss lights after a rough streak and tempts you back in.",
        "choices": [
            "Step away for water",
            "Bet again right now",
            "Pause and check your balance",
        ],
        "intervention_line": "Chasing losses usually deepens the pressure.",
    },
    "peer_pressure": {
        "title": "Peer Pressure",
        "text": "A group nearby laughs and insists one quick round would make the night better.",
        "choices": [
            "Say no and redirect",
            "Join to fit in",
            "Stay nearby but watch",
        ],
        "intervention_line": "Other people should not set your risk level.",
    },
    "just_one_more": {
        "title": "Just One More",
        "text": "The late-night machine glows like a final chance even though you feel tired already.",
        "choices": [
            "Leave before another spin",
            "Take one more spin",
            "Text someone for support",
        ],
        "intervention_line": "One more round often extends the spiral.",
    },
}

FALLBACK_OUTCOMES = {
    "loss_chasing": {
        "safer": {
            "result_text": "You break the streak of panic and give yourself space to think clearly.",
            "stat_changes": {"money": 0, "stress": -5, "urge": -8, "self_control": 6, "awareness": 4},
            "intervention_line": "Distance helps losses feel smaller and more manageable.",
        },
        "neutral": {
            "result_text": "You hesitate, watch the machine, and feel the pressure loosen only slightly.",
            "stat_changes": {"money": 0, "stress": -1, "urge": -2, "self_control": 1, "awareness": 2},
            "intervention_line": "A pause is useful, but leaving would reduce the pull further.",
        },
        "risky": {
            "result_text": "The extra bet adds more pressure than relief and the urge spikes again.",
            "stat_changes": {"money": -18, "stress": 8, "urge": 10, "self_control": -8, "awareness": -3},
            "intervention_line": "Trying to win it back usually increases the damage.",
        },
    },
    "peer_pressure": {
        "safer": {
            "result_text": "You hold your boundary, and the room feels less powerful over you.",
            "stat_changes": {"money": 0, "stress": -2, "urge": -6, "self_control": 5, "awareness": 5},
            "intervention_line": "Boundaries protect both money and confidence.",
        },
        "neutral": {
            "result_text": "Staying close keeps the social pressure alive even without placing a bet.",
            "stat_changes": {"money": 0, "stress": 2, "urge": 4, "self_control": 0, "awareness": 1},
            "intervention_line": "Being near the action can still feed the urge.",
        },
        "risky": {
            "result_text": "Joining in buys approval for a moment, but it raises the risk fast.",
            "stat_changes": {"money": -15, "stress": 5, "urge": 8, "self_control": -6, "awareness": -3},
            "intervention_line": "Fitting in is costly when the choice is not yours.",
        },
    },
    "just_one_more": {
        "safer": {
            "result_text": "Leaving now interrupts the late-night tunnel vision before it grows.",
            "stat_changes": {"money": 0, "stress": -4, "urge": -7, "self_control": 6, "awareness": 4},
            "intervention_line": "Stopping while tired protects judgment and money.",
        },
        "neutral": {
            "result_text": "You stall for time, and the urge hangs around without taking full control.",
            "stat_changes": {"money": 0, "stress": -1, "urge": -3, "self_control": 2, "awareness": 3},
            "intervention_line": "Support works best when it leads to leaving the machine.",
        },
        "risky": {
            "result_text": "The extra spin extends the session and makes stopping feel harder.",
            "stat_changes": {"money": -10, "stress": 6, "urge": 9, "self_control": -7, "awareness": -4},
            "intervention_line": "One more spin often becomes several under pressure.",
        },
    },
}


def build_fallback_scene(interactable):
    risk_type = interactable.get("risk_type", "loss_chasing")
    scene = FALLBACK_SCENES[risk_type]
    return {
        "title": scene["title"],
        "text": scene["text"],
        "choices": scene["choices"][:],
        "intervention_line": scene["intervention_line"],
        "risk_type": risk_type,
        "location_label": interactable.get("label", "Unknown hotspot"),
        "game_over": False,
    }


def sanitize_scene(data, interactable):
    fallback = build_fallback_scene(interactable)
    if not isinstance(data, dict):
        return fallback

    risk_type = data.get("risk_type")
    if risk_type not in RISK_TYPES:
        risk_type = fallback["risk_type"]

    return {
        "title": clean_text(data.get("title"), 32) or fallback["title"],
        "text": clean_text(data.get("scene_text") or data.get("text"), 220) or fallback["text"],
        "choices": clean_choices(data.get("choices"), fallback["choices"]),
        "intervention_line": clean_text(data.get("intervention_line"), 90) or fallback["intervention_line"],
        "risk_type": risk_type,
        "location_label": interactable.get("label", fallback["location_label"]),
        "game_over": bool(data.get("game_over", False)),
    }


def build_fallback_outcome(risk_type, choice_text):
    tone = classify_choice(choice_text)
    template = FALLBACK_OUTCOMES[risk_type][tone]
    return {
        "result_text": template["result_text"],
        "stat_changes": template["stat_changes"].copy(),
        "intervention_line": template["intervention_line"],
        "game_over": False,
    }


def sanitize_outcome(data, scene, choice_text):
    fallback = build_fallback_outcome(scene["risk_type"], choice_text)
    if not isinstance(data, dict):
        return fallback

    return {
        "result_text": clean_text(data.get("result_text"), 220) or fallback["result_text"],
        "stat_changes": clean_stat_changes(data.get("stat_changes"), fallback["stat_changes"]),
        "intervention_line": clean_text(data.get("intervention_line"), 90) or fallback["intervention_line"],
        "game_over": bool(data.get("game_over", False)),
    }


def apply_outcome(stats, outcome):
    updated = stats.copy()
    for key in STAT_KEYS:
        updated[key] = updated.get(key, 0) + outcome["stat_changes"].get(key, 0)

    updated["money"] = clamp(updated["money"], 0, 999)
    for key in ("stress", "urge", "self_control", "awareness"):
        updated[key] = clamp(updated[key], 0, 100)
    return updated


def create_history_entry(scene, choice_text, outcome):
    return {
        "risk_type": scene["risk_type"],
        "location": scene["location_label"],
        "choice": choice_text,
        "result": outcome["result_text"],
    }


def classify_choice(choice_text):
    text = (choice_text or "").lower()
    safer_words = ("leave", "walk", "step away", "water", "support", "text", "pause", "check", "no")
    risky_words = ("bet", "spin", "join", "again", "more", "play", "double", "fit in")
    if any(word in text for word in safer_words):
        return "safer"
    if any(word in text for word in risky_words):
        return "risky"
    return "neutral"


def clean_choices(choices, fallback):
    if not isinstance(choices, list):
        return fallback[:]

    cleaned = []
    for choice in choices[:3]:
        text = clean_text(choice, 70)
        if text:
            cleaned.append(text)

    while len(cleaned) < 2:
        cleaned.append(fallback[len(cleaned)])
    return cleaned


def clean_stat_changes(changes, fallback):
    if not isinstance(changes, dict):
        return fallback.copy()

    cleaned = {}
    for key in STAT_KEYS:
        value = changes.get(key, fallback.get(key, 0))
        if not isinstance(value, (int, float)):
            value = fallback.get(key, 0)
        value = int(round(value))
        if key == "money":
            cleaned[key] = clamp(value, -40, 25)
        else:
            cleaned[key] = clamp(value, -15, 15)
    return cleaned


def clean_text(value, limit):
    if not isinstance(value, str):
        return ""
    text = " ".join(value.strip().split())
    return text[:limit].strip()


def clamp(value, low, high):
    return max(low, min(high, value))
