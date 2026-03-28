# PROJECT: Gambling Prevention Game (Pygame + LLM)

## Goal
Build a small, playable Python Pygame game in 3 days.

## Constraints
- Python + Pygame only
- Must include simple raycasting (first-person)
- Must include LLM-based intervention system
- Must be playable and demoable
- Keep everything simple and modular

## Structure (must follow exactly)

gambling_prevention_game/
├── main.py
├── settings.py
├── player.py
├── world.py
├── raycast.py
├── events.py
├── llm_agent.py
├── ui.py
├── data/
│   └── player_state.json
├── assets/
│   ├── textures/
│   ├── sprites/
│   └── ui/

## Development Rules
- Keep each file under ~200–300 lines
- Avoid overengineering
- Use simple functions, not complex OOP
- Prioritize working prototype over completeness

## Game Loop Priority
1. Movement
2. Raycasting
3. Interaction
4. Stats
5. LLM integration

## LLM Behavior
- Input: last actions + stats
- Output: ONE short sentence (max 15 words)
- Must be relevant to player behavior
- Must NOT be verbose or generic

## Failure Handling
- If LLM fails → return fallback text
- Game must never crash due to API

## Output Style
- Write complete working code
- Do NOT leave TODOs
- Do NOT skip implementations
- Always ensure code runs