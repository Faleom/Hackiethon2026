import json
import os
import re
import urllib.error
import urllib.request

from events import sanitize_outcome, sanitize_scene

DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"


def generate_scene(history, stats, interactable):
    prompt = build_scene_prompt(history, stats, interactable)
    raw = request_llm_json(
        system_message=(
            "You create concise, realistic gambling-risk scenes. "
            "Return valid JSON only and keep choices actionable."
        ),
        prompt=prompt,
        max_output_tokens=320,
    )
    data = parse_json_object(raw)
    return sanitize_scene(data, interactable)


def resolve_choice(scene, choice_index, history, stats):
    choice_text = scene["choices"][choice_index]
    prompt = build_outcome_prompt(scene, choice_text, history, stats)
    raw = request_llm_json(
        system_message=(
            "You resolve gambling-risk choices with realistic consequences. "
            "Return valid JSON only with small stat shifts."
        ),
        prompt=prompt,
        max_output_tokens=260,
    )
    data = parse_json_object(raw)
    return sanitize_outcome(data, scene, choice_text)


def get_intervention(history, stats):
    last_entry = history[-1] if history else {}
    last_text = ""
    if isinstance(last_entry, dict):
        last_text = " ".join(
            str(last_entry.get(key, "")) for key in ("risk_type", "choice", "result")
        ).lower()
    elif isinstance(last_entry, str):
        last_text = last_entry.lower()

    if stats["money"] <= 20:
        return "Money is low; protecting what remains matters more than recovering losses."
    if "peer_pressure" in last_text or stats["awareness"] >= 70:
        return "Other people should not decide your risk tonight."
    if "loss" in last_text or stats["urge"] >= 75:
        return "A loss does not become safer by chasing it."
    if stats["stress"] >= 70:
        return "High stress narrows judgment, so slow the next decision down."
    if stats["self_control"] >= 70 and stats["awareness"] >= 60:
        return "You are spotting the risk early; keep following that instinct."
    return "Explore the room and notice which situations increase pressure most."


def build_scene_prompt(history, stats, interactable):
    return f"""Create the next gambling-prevention scene for a first-person game.

Recent history:
{format_history(history)}

Current stats:
{format_stats(stats)}

Location:
- Label: {interactable.get("label", "Unknown hotspot")}
- Location type: {interactable.get("location_type", "general")}
- Risk type: {interactable.get("risk_type", "loss_chasing")}
- Scene hint: {interactable.get("scene_hint", "The player feels tempted to keep going.")}

Return valid JSON only:
{{
  "title": "Short scene title",
  "scene_text": "One short scene description under 45 words.",
  "choices": ["Choice one", "Choice two", "Choice three"],
  "intervention_line": "One supportive sentence under 15 words.",
  "risk_type": "{interactable.get("risk_type", "loss_chasing")}",
  "game_over": false
}}

Rules:
- Keep the tone realistic, grounded, and non-judgmental.
- Do not write fantasy or RPG narration.
- Give 2 or 3 specific choices, each under 8 words.
- Choices should include a safer option and a riskier option.
- Keep the intervention_line specific to this moment.
- Output JSON only."""


def build_outcome_prompt(scene, choice_text, history, stats):
    return f"""Resolve the player's choice in a gambling-prevention game.

Recent history:
{format_history(history)}

Current stats:
{format_stats(stats)}

Current scene:
- Title: {scene["title"]}
- Risk type: {scene["risk_type"]}
- Scene text: {scene["text"]}
- Chosen option: {choice_text}

Return valid JSON only:
{{
  "result_text": "One short consequence description under 40 words.",
  "stat_changes": {{
    "money": 0,
    "stress": 0,
    "urge": 0,
    "self_control": 0,
    "awareness": 0
  }},
  "intervention_line": "One supportive sentence under 15 words.",
  "game_over": false
}}

Rules:
- Make the result feel realistic and immediate.
- Keep money changes small, between -40 and 25.
- Keep other stat changes small, between -15 and 15.
- Positive safer choices should usually lower urge or stress and raise awareness or self_control.
- Risky choices should usually lower money and self_control while raising urge or stress.
- Output JSON only."""


def format_history(history):
    if not history:
        return "- None yet"

    lines = []
    for entry in history[-5:]:
        if isinstance(entry, dict):
            lines.append(
                f"- {entry.get('risk_type', 'scene')}: chose {entry.get('choice', 'unknown')}; "
                f"result {entry.get('result', 'unknown')}"
            )
        else:
            lines.append(f"- {entry}")
    return "\n".join(lines)


def format_stats(stats):
    return (
        f"- money: {stats['money']}\n"
        f"- stress: {stats['stress']}\n"
        f"- urge: {stats['urge']}\n"
        f"- self_control: {stats['self_control']}\n"
        f"- awareness: {stats['awareness']}"
    )


def request_llm_json(system_message, prompt, max_output_tokens):
    openai_key = os.getenv("OPENAI_API_KEY")
    openai_model = os.getenv("OPENAI_MODEL")
    if openai_key and openai_model:
        return request_openai_json(openai_key, openai_model, system_message, prompt, max_output_tokens)

    groq_key = os.getenv("GROQ_API_KEY")
    if groq_key:
        groq_model = os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL)
        return request_groq_json(groq_key, groq_model, system_message, prompt, max_output_tokens)
    return ""


def request_openai_json(api_key, model, system_message, prompt, max_output_tokens):
    payload = {
        "model": model,
        "input": [
            {"role": "system", "content": [{"type": "input_text", "text": system_message}]},
            {"role": "user", "content": [{"type": "input_text", "text": prompt}]},
        ],
        "max_output_tokens": max_output_tokens,
    }
    return post_json(
        url="https://api.openai.com/v1/responses",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        payload=payload,
        response_type="responses",
    )


def request_groq_json(api_key, model, system_message, prompt, max_output_tokens):
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_message},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.7,
        "max_tokens": max_output_tokens,
    }
    return post_json(
        url=os.getenv("GROQ_API_URL", "https://api.groq.com/openai/v1/chat/completions"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        payload=payload,
        response_type="chat",
    )


def post_json(url, headers, payload, response_type):
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=6) as response:
            body = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError):
        return ""
    except Exception:
        return ""

    if response_type == "responses":
        return extract_responses_text(body)
    if response_type == "chat":
        return extract_chat_text(body)
    return ""


def extract_responses_text(body):
    for item in body.get("output", []):
        for content in item.get("content", []):
            if content.get("type") == "output_text":
                return content.get("text", "").strip()
    return ""


def extract_chat_text(body):
    choices = body.get("choices", [])
    if not choices:
        return ""
    message = choices[0].get("message", {})
    return str(message.get("content", "")).strip()


def parse_json_object(raw_text):
    if not isinstance(raw_text, str):
        return {}
    match = re.search(r"\{[\s\S]*\}", raw_text.strip())
    if not match:
        return {}
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return {}
