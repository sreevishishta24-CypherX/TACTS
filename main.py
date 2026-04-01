"""
main.py — FastAPI backend for the AI Debate System
WebSocket endpoint streams the debate in real time.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import json
import asyncio

from scraper import gather_topic_context
from debate_engine import run_debate

app = FastAPI(title="AI Debate System", version="1.0.0")

# Allow React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"status": "Debate System API running", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.websocket("/ws/debate")
async def debate_websocket(websocket: WebSocket):
    """
    WebSocket endpoint for live debate streaming.

    Client sends:  { "topic": "your topic here" }
    Server streams: JSON events (message_start, token, message_end, status, done, error)
    """
    await websocket.accept()
    print("[WS] Client connected")

    try:
        # Receive debate topic from client
        raw = await websocket.receive_text()
        data = json.loads(raw)
        topic = data.get("topic", "").strip()
        rounds = data.get("rounds", 3)

        if not topic:
            await websocket.send_text(json.dumps({
                "type": "error",
                "message": "No topic provided."
            }))
            await websocket.close()
            return

        print(f"[WS] Debate topic received: '{topic}', rounds: {rounds}")

        # Notify client: scraping has started
        await websocket.send_text(json.dumps({
            "type": "status",
            "message": f"🔍 Researching '{topic}' on the web..."
        }))

        # Gather factual context via web scraping
        context = await asyncio.to_thread(gather_topic_context, topic)

        await websocket.send_text(json.dumps({
            "type": "status",
            "message": "✅ Research complete. Starting debate..."
        }))

        # Send scraped context to client for display
        await websocket.send_text(json.dumps({
            "type": "context",
            "content": context
        }))

        # Define the event sender
        async def send_event(event: dict):
            try:
                await websocket.send_text(json.dumps(event))
            except Exception as e:
                print(f"[WS] Send error: {e}")

        # Run the full debate
        await run_debate(topic=topic, context=context, send_event=send_event, num_rounds=rounds)

    except WebSocketDisconnect:
        print("[WS] Client disconnected")
    except json.JSONDecodeError:
        await websocket.send_text(json.dumps({
            "type": "error",
            "message": "Invalid JSON received."
        }))
    except Exception as e:
        print(f"[WS] Unexpected error: {e}")
        try:
            await websocket.send_text(json.dumps({
                "type": "error",
                "message": f"Server error: {str(e)}"
            }))
        except Exception:
            pass
    finally:
        print("[WS] Connection closed")
