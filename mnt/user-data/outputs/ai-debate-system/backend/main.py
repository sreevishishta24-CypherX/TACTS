"""
main.py — FastAPI backend for the AI Debate System.

Endpoints:
  GET  /health           — Health check + Ollama connectivity check
  POST /debate/start     — Start debate (returns debate_id)
  WS   /debate/ws/{id}  — WebSocket stream of debate events
  GET  /models/status    — Check which Ollama models are available
"""

import asyncio
import json
import logging
import uuid
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from scraper import gather_context
from debate_engine import run_debate, MODELS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# In-memory store for pending debate sessions
debate_sessions: dict[str, dict] = {}

OLLAMA_BASE = "http://localhost:11434"


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 AI Debate System backend starting up...")
    yield
    logger.info("🛑 Backend shutting down.")


app = FastAPI(
    title="AI Debate System",
    description="3-model Ollama debate backend with web scraping context",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Schemas ───────────────────────────────────────────────────────────────────

class DebateRequest(BaseModel):
    topic: str

    class Config:
        json_schema_extra = {"example": {"topic": "Artificial Intelligence will replace human jobs"}}


# ─── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    """Check backend and Ollama connectivity."""
    ollama_ok = False
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            resp = await client.get(f"{OLLAMA_BASE}/api/tags")
            ollama_ok = resp.status_code == 200
    except Exception:
        pass
    return {
        "status": "ok",
        "ollama_connected": ollama_ok,
        "models": {k: v["ollama"] for k, v in MODELS.items()},
    }


@app.get("/models/status")
async def models_status():
    """Return which Ollama models are pulled and ready."""
    try:
        async with httpx.AsyncClient(timeout=8) as client:
            resp = await client.get(f"{OLLAMA_BASE}/api/tags")
            data = resp.json()
            available = [m["name"] for m in data.get("models", [])]
    except Exception:
        available = []

    result = {}
    for role, info in MODELS.items():
        model_name = info["ollama"]
        # Check prefix match (smollm2 may appear as smollm2:latest, etc.)
        is_ready = any(a.startswith(model_name.split(":")[0]) for a in available)
        result[role] = {
            "model": model_name,
            "name": info["name"],
            "color": info["color"],
            "ready": is_ready,
        }
    return result


@app.post("/debate/start")
async def start_debate(request: DebateRequest):
    """
    Validate topic, scrape context, create a debate session.
    Returns a debate_id to connect via WebSocket.
    """
    topic = request.topic.strip()
    if not topic:
        raise HTTPException(status_code=400, detail="Topic cannot be empty.")
    if len(topic) > 300:
        raise HTTPException(status_code=400, detail="Topic too long (max 300 chars).")

    debate_id = str(uuid.uuid4())

    # Scrape context in background (non-blocking enough for startup)
    logger.info(f"🔍 Scraping context for topic: '{topic}'")
    try:
        context = await asyncio.to_thread(gather_context, topic)
    except Exception as e:
        logger.warning(f"Scraping failed: {e}")
        context = f"Topic: {topic}\n(No external context available — models will use general knowledge.)"

    debate_sessions[debate_id] = {
        "topic": topic,
        "context": context,
        "status": "ready",
    }

    logger.info(f"✅ Debate session created: {debate_id}")
    return {
        "debate_id": debate_id,
        "topic": topic,
        "context_preview": context[:200] + "..." if len(context) > 200 else context,
    }


@app.websocket("/debate/ws/{debate_id}")
async def debate_websocket(websocket: WebSocket, debate_id: str):
    """WebSocket endpoint — streams debate events to the frontend."""
    await websocket.accept()
    logger.info(f"🔗 WebSocket connected for debate: {debate_id}")

    session = debate_sessions.get(debate_id)
    if not session:
        await websocket.send_json({"type": "error", "message": "Debate session not found."})
        await websocket.close()
        return

    topic = session["topic"]
    context = session["context"]
    session["status"] = "running"

    try:
        # Send kickoff info
        await websocket.send_json({
            "type": "debate_info",
            "topic": topic,
            "context_preview": context[:300],
            "models": {k: {"name": v["name"], "color": v["color"], "emoji": v["emoji"]}
                       for k, v in MODELS.items()},
        })

        async for event in run_debate(topic, context):
            await websocket.send_json(event)

            # Allow client to disconnect cleanly mid-stream
            try:
                await asyncio.wait_for(websocket.receive_text(), timeout=0.01)
            except (asyncio.TimeoutError, Exception):
                pass

        session["status"] = "done"

    except WebSocketDisconnect:
        logger.info(f"🔌 WebSocket disconnected: {debate_id}")
        session["status"] = "disconnected"
    except Exception as e:
        logger.error(f"❌ Debate error: {e}")
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass
    finally:
        debate_sessions.pop(debate_id, None)
