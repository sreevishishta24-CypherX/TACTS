"""
debate_engine.py — Orchestrates multi-round debates between three Ollama models.

Roles:
  Model 1 — gemma2:2b    — PROPONENT  (argues FOR the topic)       → Purple
  Model 2 — llama3.2:3b  — CRITIC     (argues AGAINST / finds flaws) → Blue
  Model 3 — smollm2      — MEDIATOR   (balances, justifies, concludes) → Green
"""

import asyncio
import json
import logging
from typing import AsyncGenerator
import httpx

logger = logging.getLogger(__name__)

OLLAMA_BASE = "http://localhost:11434"

MODELS = {
    "proponent": {
        "id": "model1",
        "name": "Proponent",
        "ollama": "gemma2:2b",
        "color": "purple",
        "emoji": "🟣",
        "role_prompt": (
            "You are the PROPONENT in a structured debate. Your role is to argue "
            "STRONGLY IN FAVOUR of the given topic. Provide compelling arguments, "
            "cite facts when available, and counter any criticisms. Be persuasive, "
            "confident, and constructive. Keep responses under 120 words. "
            "Do NOT repeat yourself across rounds — build on prior arguments."
        ),
    },
    "critic": {
        "id": "model2",
        "name": "Critic",
        "ollama": "llama3.2:3b",
        "color": "blue",
        "emoji": "🔵",
        "role_prompt": (
            "You are the CRITIC in a structured debate. Your role is to challenge "
            "the topic and the proponent's arguments. Identify flaws, risks, "
            "counterexamples, and weaknesses. Be sharp, analytical, and evidence-based. "
            "Keep responses under 120 words. "
            "Do NOT repeat yourself across rounds — escalate your critique each round."
        ),
    },
    "mediator": {
        "id": "model3",
        "name": "Mediator",
        "ollama": "smollm2",
        "color": "green",
        "emoji": "🟢",
        "role_prompt": (
            "You are the MEDIATOR in a structured debate. Your role is to listen to "
            "both sides, acknowledge valid points from each, identify common ground, "
            "and offer a balanced justification or synthesis. Be fair, measured, and wise. "
            "Keep responses under 120 words. "
            "Do NOT just summarize — offer genuine insight and bridge the gap."
        ),
    },
}

ROUND_INSTRUCTIONS = {
    1: {
        "proponent": "Give your opening argument IN FAVOUR of: {topic}",
        "critic": "Give your opening argument AGAINST: {topic}",
        "mediator": "Offer your initial balanced perspective on: {topic}",
    },
    2: {
        "proponent": (
            "The Critic said: '{critic_last}'. "
            "Rebut this criticism and strengthen your case FOR: {topic}"
        ),
        "critic": (
            "The Proponent said: '{proponent_last}'. "
            "Tear apart their argument and reinforce your case AGAINST: {topic}"
        ),
        "mediator": (
            "The Proponent argued: '{proponent_last}'. "
            "The Critic countered: '{critic_last}'. "
            "Find the truth between these positions on: {topic}"
        ),
    },
    3: {
        "proponent": (
            "Give your CLOSING STATEMENT defending: {topic}. "
            "Address the Critic's strongest point and leave the audience convinced."
        ),
        "critic": (
            "Give your CLOSING STATEMENT rejecting: {topic}. "
            "Land your strongest blow and leave the audience with doubt."
        ),
        "mediator": (
            "Give a FINAL VERDICT on the debate about: {topic}. "
            "Who made stronger points? What should the audience take away? Be decisive."
        ),
    },
}


async def stream_ollama(model_name: str, prompt: str) -> AsyncGenerator[str, None]:
    """Stream tokens from Ollama generate endpoint."""
    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": True,
        "options": {"temperature": 0.75, "num_predict": 180},
    }
    async with httpx.AsyncClient(timeout=60.0) as client:
        async with client.stream(
            "POST", f"{OLLAMA_BASE}/api/generate", json=payload
        ) as response:
            async for line in response.aiter_lines():
                if not line.strip():
                    continue
                try:
                    data = json.loads(line)
                    token = data.get("response", "")
                    if token:
                        yield token
                    if data.get("done"):
                        break
                except json.JSONDecodeError:
                    continue


def build_prompt(role_key: str, round_num: int, topic: str, context: str, history: dict) -> str:
    """Build the full prompt for a model's turn."""
    model_info = MODELS[role_key]
    instruction_template = ROUND_INSTRUCTIONS[round_num][role_key]

    # Fill in history references
    instruction = instruction_template.format(
        topic=topic,
        proponent_last=history.get("proponent", "No statement yet."),
        critic_last=history.get("critic", "No statement yet."),
        mediator_last=history.get("mediator", "No statement yet."),
    )

    prompt = (
        f"{model_info['role_prompt']}\n\n"
        f"RESEARCH CONTEXT (use facts from here when relevant):\n{context}\n\n"
        f"DEBATE TOPIC: {topic}\n"
        f"ROUND {round_num} of 3\n\n"
        f"YOUR TASK: {instruction}\n\n"
        f"YOUR RESPONSE:"
    )
    return prompt


async def run_debate(topic: str, context: str) -> AsyncGenerator[dict, None]:
    """
    Generator that yields debate events as dicts:
      { "type": "start_turn",  "role": ..., "round": ..., "model": ... }
      { "type": "token",       "role": ..., "token": ... }
      { "type": "end_turn",    "role": ..., "text": ... }
      { "type": "round_start", "round": ... }
      { "type": "debate_end" }
    """
    history = {"proponent": "", "critic": "", "mediator": ""}
    order = ["proponent", "critic", "mediator"]

    for round_num in range(1, 4):
        yield {"type": "round_start", "round": round_num}
        await asyncio.sleep(0.3)

        for role_key in order:
            model_info = MODELS[role_key]
            prompt = build_prompt(role_key, round_num, topic, context, history)

            yield {
                "type": "start_turn",
                "role": role_key,
                "round": round_num,
                "model": model_info["ollama"],
                "name": model_info["name"],
                "color": model_info["color"],
                "emoji": model_info["emoji"],
            }

            full_text = ""
            async for token in stream_ollama(model_info["ollama"], prompt):
                full_text += token
                yield {"type": "token", "role": role_key, "token": token}

            history[role_key] = full_text.strip()[:300]  # keep for next round refs

            yield {
                "type": "end_turn",
                "role": role_key,
                "text": full_text.strip(),
            }

            # Small pause between speakers
            await asyncio.sleep(0.5)

    yield {"type": "debate_end"}
