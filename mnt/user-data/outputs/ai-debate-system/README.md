# ⚡ DebateForge — AI 3-Model Debate System

A real-time debate platform powered by three local Ollama models, a Python FastAPI backend, and a React frontend. Enter any topic, and watch the models debate across 3 rounds — live-streamed with web-scraped research context.

---

## 🎭 The Three Debaters

| Model | Role | Color | Ollama Tag | Personality |
|-------|------|-------|------------|-------------|
| **gemma2:2b** | 🟣 Proponent | Purple | `gemma2:2b` | Argues **strongly IN FAVOUR** of the topic |
| **llama3.2:3b** | 🔵 Critic | Blue | `llama3.2:3b` | Argues **strongly AGAINST**, finds flaws |
| **smollm2** | 🟢 Mediator | Green | `smollm2` | **Balances both sides**, finds truth, gives a verdict |

---

## 🏗️ Folder Structure

```
ai-debate-system/
├── backend/
│   ├── main.py            ← FastAPI app (REST + WebSocket endpoints)
│   ├── debate_engine.py   ← 3-round debate orchestrator + Ollama streaming
│   ├── scraper.py         ← Web scraping (Wikipedia + DuckDuckGo)
│   └── requirements.txt   ← Python dependencies
│
├── frontend/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── components/
│   │   │   ├── DebateChat.jsx    ← Live chat bubble UI
│   │   │   ├── ModelLegend.jsx   ← Model cards with status
│   │   │   ├── StatusBar.jsx     ← Round progress + speaker indicator
│   │   │   └── TopicInput.jsx    ← Topic form + suggestions
│   │   ├── App.jsx          ← Main app state & WebSocket logic
│   │   ├── main.jsx         ← React entry point
│   │   └── index.css        ← Full design system (dark theme)
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

---

## 📋 Requirements

### System Requirements
- **OS**: macOS, Linux, or Windows (WSL2 recommended)
- **RAM**: Minimum 8 GB (16 GB recommended for all 3 models simultaneously)
- **Disk**: ~5 GB for all 3 models
- **Python**: 3.11 or higher
- **Node.js**: 18 or higher
- **npm**: 9 or higher
- **Ollama**: Latest version

---

## 🚀 Setup & Installation

### Step 1 — Install Ollama

```bash
# macOS / Linux
curl -fsSL https://ollama.com/install.sh | sh

# Windows: Download from https://ollama.com/download
```

Verify it's running:
```bash
ollama --version
```

### Step 2 — Pull the Three Models

Run these commands one by one. Each download may take a few minutes:

```bash
ollama pull gemma2:2b
ollama pull llama3.2:3b
ollama pull smollm2
```

Verify all models are available:
```bash
ollama list
# Should show: gemma2:2b, llama3.2:3b, smollm2
```

Start Ollama server (if not already running):
```bash
ollama serve
# Runs on http://localhost:11434 by default
```

---

### Step 3 — Set Up the Python Backend

Navigate to the backend folder:
```bash
cd ai-debate-system/backend
```

Create and activate a virtual environment:
```bash
# Create venv
python3 -m venv venv

# Activate (macOS/Linux)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

Start the FastAPI server:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
🚀 AI Debate System backend starting up...
```

Test the backend is working:
```bash
curl http://localhost:8000/health
# Expected: {"status":"ok","ollama_connected":true,...}
```

Check model status:
```bash
curl http://localhost:8000/models/status
```

---

### Step 4 — Set Up the React Frontend

Open a NEW terminal window. Navigate to the frontend folder:
```bash
cd ai-debate-system/frontend
```

Install Node dependencies:
```bash
npm install
```

Start the development server:
```bash
npm run dev
```

You should see:
```
  VITE v5.x.x  ready in 300ms
  ➜  Local:   http://localhost:5173/
```

Open your browser and go to: **http://localhost:5173**

---

## 🎮 How to Use

1. **Open** http://localhost:5173 in your browser
2. **Check** the model status cards — all three should show "✓ Ready"
3. **Enter** a debate topic in the text box (or click a suggestion chip)
4. **Click** "Start Debate" — the system will:
   - 🔍 Scrape Wikipedia and DuckDuckGo for research context
   - 🟣 Start Round 1: Opening Statements from all 3 models
   - 🔵 Start Round 2: Rebuttals — each model attacks the others
   - 🟢 Start Round 3: Closing Arguments + Mediator Verdict
5. **Watch** the debate stream live in the chat UI
6. **Click** "New Debate" to start again with a different topic

---

## 🔄 Debate Flow (3 Rounds)

```
┌─────────────────────────────────────────────────┐
│              ROUND 1: Opening Statements         │
│  🟣 Proponent  → Argues FOR the topic            │
│  🔵 Critic     → Argues AGAINST the topic        │
│  🟢 Mediator   → Initial balanced perspective    │
└─────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────┐
│              ROUND 2: Rebuttals                  │
│  🟣 Proponent  → Rebuts the Critic's argument    │
│  🔵 Critic     → Tears apart Proponent's case    │
│  🟢 Mediator   → Finds truth between positions   │
└─────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────┐
│              ROUND 3: Closing Arguments          │
│  🟣 Proponent  → Final defence of the topic      │
│  🔵 Critic     → Final rejection of the topic    │
│  🟢 Mediator   → FINAL VERDICT + takeaway        │
└─────────────────────────────────────────────────┘
```

---

## 🌐 API Reference

### REST Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Check backend + Ollama connectivity |
| `GET` | `/models/status` | Check which models are pulled & ready |
| `POST` | `/debate/start` | Start a debate, returns `debate_id` |

**POST /debate/start — Request Body:**
```json
{
  "topic": "Artificial Intelligence will replace human jobs"
}
```

**POST /debate/start — Response:**
```json
{
  "debate_id": "uuid-string",
  "topic": "...",
  "context_preview": "First 200 chars of scraped context..."
}
```

### WebSocket

| Endpoint | Description |
|----------|-------------|
| `WS /debate/ws/{debate_id}` | Stream debate events in real-time |

**WebSocket Event Types:**

```json
// Debate metadata sent on connect
{ "type": "debate_info", "topic": "...", "context_preview": "...", "models": {...} }

// New round begins
{ "type": "round_start", "round": 1 }

// A model starts speaking
{ "type": "start_turn", "role": "proponent", "round": 1, "model": "gemma2:2b", ... }

// Streaming token
{ "type": "token", "role": "proponent", "token": "AI " }

// Model finished speaking
{ "type": "end_turn", "role": "proponent", "text": "Full response text..." }

// Debate over
{ "type": "debate_end" }

// Error
{ "type": "error", "message": "Error description" }
```

---

## 🕷️ Web Scraping

The scraper (`scraper.py`) automatically gathers research before the debate:

- **Wikipedia**: Fetches the intro/summary section for the topic
- **DuckDuckGo**: Grabs top 3 result snippets for `{topic} facts arguments`

This context is injected into every model's prompt so they debate with real facts, not just training knowledge.

If scraping fails (network issue, blocked, etc.), the debate still runs — models fall back to their training knowledge.

---

## 🛠️ Configuration & Customization

### Change Number of Rounds
Edit `debate_engine.py`, the `ROUND_INSTRUCTIONS` dict and the loop range in `run_debate()`:
```python
for round_num in range(1, 5):  # Change to 4 rounds
```

### Change Model Response Length
In `debate_engine.py`, edit the `num_predict` option:
```python
"options": {"temperature": 0.75, "num_predict": 250}  # Increase for longer responses
```

### Change Model Temperature
```python
"options": {"temperature": 0.9, "num_predict": 180}  # Higher = more creative
```

### Change the Debate Roles
In `debate_engine.py`, edit the `MODELS` dict to change which Ollama model plays which role, or update `role_prompt` to give models different personalities.

### Add a 4th Model
Extend `MODELS` in `debate_engine.py`, add a new color in `index.css`, and add the role to `ROUND_INSTRUCTIONS`.

---

## ❗ Troubleshooting

### "Ollama not connected" in /health
```bash
# Make sure Ollama is running
ollama serve

# Check it's accessible
curl http://localhost:11434/api/tags
```

### "Model not found" on frontend
```bash
# Pull the missing model
ollama pull smollm2
ollama pull gemma2:2b
ollama pull llama3.2:3b

# Verify
ollama list
```

### CORS Error in browser
Make sure the backend is running on port 8000 and the frontend is on 5173. The CORS settings in `main.py` allow both by default.

### Responses are very slow
Small models like smollm2 and gemma2:2b run on CPU if you don't have a GPU. This is normal. Each response typically takes 30–90 seconds on CPU.

To speed up:
- Use Ollama with GPU acceleration (requires NVIDIA/AMD GPU)
- Reduce `num_predict` in `debate_engine.py`

### Port already in use
```bash
# Backend: Use a different port
uvicorn main:app --port 8001

# Frontend: Update API_BASE in App.jsx to match
const API_BASE = "http://localhost:8001";
```

---

## 🧰 Tech Stack

| Layer | Technology |
|-------|-----------|
| LLM Runtime | [Ollama](https://ollama.com/) |
| Models | gemma2:2b, llama3.2:3b, smollm2 |
| Backend Framework | [FastAPI](https://fastapi.tiangolo.com/) |
| Streaming | WebSocket (native FastAPI) |
| HTTP Client | httpx (async) |
| Web Scraping | requests + BeautifulSoup4 |
| Frontend | React 18 + Vite |
| Styling | Pure CSS (custom design system) |
| Fonts | Syne, JetBrains Mono, Inter |

---

## 📄 License

MIT — Free for personal and educational use.
