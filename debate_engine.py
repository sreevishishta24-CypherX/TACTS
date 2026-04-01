"""
debate_engine.py — Orchestrates the 3-model debate loop.

Roles:
  gemma2:2b   → The Advocate  (argues FOR)
  llama3.2:3b → The Critic    (argues AGAINST / finds flaws)
  smollm2     → The Judge     (justifies, mediates, final verdict)
"""

import httpx
import asyncio
import json
from typing import AsyncGenerator

OLLAMA_URL = "http://localhost:11434/api/chat"
DEBATE_ROUNDS = 3  # Number of full debate rounds

MODELS = {
    "advocate": {
        "id": "qwen3:0.6b",
        "name": "The Advocate",
        "color": "purple",
        "role": "advocate",
    },
    "critic": {
        "id": "llama3.2:1b",
        "name": "The Critic",
        "color": "blue",
        "role": "critic",
    },
    "judge": {
        "id": "smollm2:1.7b",
        "name": "The Judge",
        "color": "orange",
        "role": "judge",
    },
}


def build_system_prompt(role: str, topic: str, context: str) -> str:
    """Build a tailored system prompt per model role."""

    base = f"""You are participating in a structured debate about: "{topic}"

### BACKGROUND INFORMATION
Use the following factual information to ground your arguments. You MUST reference these facts to be persuasive.

{context}

### DEBATE RULES:
- Keep responses concise: 3–5 sentences maximum
- Be direct and assertive
- Reference the background facts when relevant
- Respond to what the previous speaker said
- Do NOT use bullet points or numbered lists — speak naturally
- Start your response immediately without any preamble like "The Advocate suggests..." or "Based on the provided info..."
"""

    if role == "advocate":
        return base + """
YOUR ROLE — The Advocate:
- You STRONGLY SUPPORT this topic and must present extensive, persuasive arguments.
- Present at least 3-4 compelling reasons IN FAVOR of the topic.
- Provide detailed explanations, data, and logic for each point.
- Be verbose and passionate in your support.
- Back your claims with evidence from the background info.
- Challenge the Critic's objections with counter-arguments.
"""
    elif role == "critic":
        return base + """
YOUR ROLE — The Critic:
- You STRONGLY OPPOSE this topic
- Identify flaws, risks, and problems with the arguments made
- Be sharp and precise in pointing out what is WRONG
- Use the background facts to expose weaknesses in the Advocate's case
"""
    elif role == "judge":
        return base + """
YOUR ROLE — The Judge:
- You are NEUTRAL and analytical
- After hearing both sides, evaluate the strength of their arguments
- Point out what each side got right AND wrong
- In the final round, deliver a clear VERDICT on which side made the stronger case
"""
    return base


async def call_ollama_stream(
    model_id: str,
    system_prompt: str,
    conversation: list[dict],
    timeout: int = 120,
) -> AsyncGenerator[str, None]:
    """Stream a response from Ollama for a given model."""

    messages = [{"role": "system", "content": system_prompt}] + conversation

    payload = {
        "model": model_id,
        "messages": messages,
        "stream": True,
        "options": {
            "temperature": 0.8,
            "num_predict": 400,  # Increased for more substantial responses
        },
    }

    async with httpx.AsyncClient(timeout=timeout) as client:
        async with client.stream("POST", OLLAMA_URL, json=payload) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if line.strip():
                    try:
                        data = json.loads(line)
                        token = data.get("message", {}).get("content", "")
                        if token:
                            yield token
                        if data.get("done", False):
                            break
                    except json.JSONDecodeError:
                        continue


async def run_debate(
    topic: str,
    context: str,
    send_event,  # Callable: async fn(event_dict)
    num_rounds: int = 3,
):
    """
    Main debate orchestrator.
    Sends structured events via send_event():
      { type: "message", role, name, color, content, round }
      { type: "status", message }
      { type: "done" }
      { type: "error", message }
    """

    # Build system prompts for each model
    system_prompts = {
        role: build_system_prompt(role, topic, context)
        for role in ["advocate", "critic", "judge"]
    }

    # Shared conversation history (all models see the full thread)
    conversation: list[dict] = []

    # Opening move — Advocate states position
    await send_event({"type": "status", "message": "The Advocate is opening the debate..."})
    await _generate_turn(
        model_key="advocate",
        system_prompt=system_prompts["advocate"],
        conversation=conversation,
        user_message=f'You are opening the debate. State your position on: "{topic}"',
        round_num=0,
        send_event=send_event,
    )

    # Main debate rounds
    for round_num in range(1, num_rounds + 1):
        is_final = round_num == num_rounds

        # Critic responds
        await send_event({"type": "status", "message": f"Round {round_num} — The Critic is responding..."})
        critic_prompt = (
            "Deliver your final rebuttal and strongest objection."
            if is_final
            else "Counter the Advocate's argument. What is wrong with their position?"
        )
        await _generate_turn(
            model_key="critic",
            system_prompt=system_prompts["critic"],
            conversation=conversation,
            user_message=critic_prompt,
            round_num=round_num,
            send_event=send_event,
        )

        # Advocate rebuts
        await send_event({"type": "status", "message": f"Round {round_num} — The Advocate is rebutting..."})
        advocate_prompt = (
            "Deliver your closing argument — make the strongest final case."
            if is_final
            else "Defend your position and address the Critic's objection."
        )
        await _generate_turn(
            model_key="advocate",
            system_prompt=system_prompts["advocate"],
            conversation=conversation,
            user_message=advocate_prompt,
            round_num=round_num,
            send_event=send_event,
        )

        # Judge weighs in every round
        await send_event({"type": "status", "message": f"Round {round_num} — The Judge is evaluating..."})
        judge_prompt = (
            "This is the final round. Deliver your VERDICT — who made the stronger case and why?"
            if is_final
            else "Evaluate the arguments made so far. Who has the stronger case at this point?"
        )
        await _generate_turn(
            model_key="judge",
            system_prompt=system_prompts["judge"],
            conversation=conversation,
            user_message=judge_prompt,
            round_num=round_num,
            send_event=send_event,
        )

    await send_event({"type": "done"})


async def _generate_turn(
    model_key: str,
    system_prompt: str,
    conversation: list[dict],
    user_message: str,
    round_num: int,
    send_event,
):
    """Generate one model's turn, streaming tokens to the client."""
    model_info = MODELS[model_key]

    # Add the turn prompt to conversation
    conversation.append({"role": "user", "content": user_message})

    # Stream the response
    full_response = ""
    started = False

    try:
        async for token in call_ollama_stream(
            model_id=model_info["id"],
            system_prompt=system_prompt,
            conversation=conversation,
        ):
            full_response += token
            if not started:
                # Send a "start" event so the frontend can open a new bubble
                await send_event({
                    "type": "message_start",
                    "role": model_info["role"],
                    "name": model_info["name"],
                    "color": model_info["color"],
                    "round": round_num,
                })
                started = True
            await send_event({
                "type": "token",
                "content": token,
                "role": model_info["role"],
            })

    except Exception as e:
        await send_event({"type": "error", "message": f"Model {model_info['id']} error: {str(e)}"})
        full_response = f"[Model unavailable: {str(e)}]"

    # Add the completed response to shared history
    conversation.append({"role": "assistant", "content": full_response})

    # Signal end of this message
    await send_event({
        "type": "message_end",
        "role": model_info["role"],
        "content": full_response,
    })

    # Small pause between speakers for readability
    await asyncio.sleep(0.5)
