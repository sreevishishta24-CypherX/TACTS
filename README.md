# 🎭 AI Debate System — Three-Model Arena

A real-time debate platform powered by three local Ollama models. Each model plays a distinct role, debates are shown in a live chat-style UI with color-coded speakers and sound notifications.

---

## 🧠 Model Roles

| Model | Color | Role | Behavior |
|---|---|---|---|
| `gemma2:2b` | 🟣 Purple | **The Advocate** | Argues FOR the topic, proposes the position |
| `llama3.2:3b` | 🔵 Blue | **The Critic** | Points out what is WRONG, counter-argues |
| `smollm2` | 🟠 Orange | **The Judge** | Justifies, mediates, and gives a verdict |

---

## 📁 Folder Structure

```
debate-system/
├── README.md                   ← You are here
│
├── backend/
│   ├── main.py                 ← FastAPI app + WebSocket endpoint
│   ├── debate_engine.py        ← Orchestrates the 3-model debate loop
│   ├── scraper.py              ← Web scraper for topic research
│   └── requirements.txt        ← Python dependencies
│
└── frontend/
    ├── package.json
    ├── public/
    │   └── index.html
    └── src/
        ├── index.js
        ├── App.jsx             ← Root component + WebSocket logic
        ├── styles/
        │   └── App.css         ← Global styles & CSS variables
        └── components/
            ├── TopicInput.jsx  ← Topic form + debate controls
            ├── DebateArena.jsx ← Live scrolling chat window
            ├── MessageBubble.jsx ← Per-message colored bubble
            └── ModelCard.jsx   ← Model status cards (header)
```

---

## ⚙️ Prerequisites

### 1. Install Ollama
```bash
# Linux/macOS
curl -fsSL https://ollama.com/install.sh | sh

# Windows: Download from https://ollama.com
```

### 2. Pull the three models
```bash
ollama pull gemma2:2b
ollama pull llama3.2:3b
ollama pull smollm2
```

### 3. Verify Ollama is running
```bash
ollama serve
# Should say: Listening on 127.0.0.1:11434
```

---

## 🐍 Backend Setup

```bash
cd backend

# Create a virtual environment
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn main:app --reload --port 8000
```

Backend runs at: `http://localhost:8000`

---

## ⚛️ Frontend Setup

```bash
cd frontend

# Install packages
npm install

# Start React dev server
npm start
```

Frontend runs at: `http://localhost:3000`

---

## 🚀 How to Use

1. Open `http://localhost:3000` in your browser
2. Type a debate topic in the input box (e.g., *"AI will replace all human jobs"*)
3. Click **Start Debate**
4. Watch the three models argue in real time!
5. The debate runs for **3 rounds** by default
6. Each new message plays a sound notification

---

## 🔊 Sound System

- Each model has its own distinct sound tone (different frequency beep)
- Sounds can be muted via the 🔔 toggle button
- Uses the Web Audio API — no external files needed

---

## 🌐 Web Scraping

Before debating, the backend:
1. Searches Wikipedia for the topic
2. Scrapes the intro paragraph
3. Injects facts into each model's system prompt

This gives the models **real factual grounding** to debate with.

---

## 🔧 Configuration

Edit `backend/debate_engine.py` to change:
- `DEBATE_ROUNDS` — number of rounds (default: 3)
- System prompts per model
- Response length (`max_tokens`)

Edit `frontend/src/App.jsx` to change:
- WebSocket URL
- UI theme colors

---

## 🐛 Troubleshooting

| Problem | Fix |
|---|---|
| `Connection refused` on port 11434 | Run `ollama serve` |
| Model not found | Run `ollama pull <model-name>` |
| CORS error | Make sure backend is on port 8000 |
| Slow responses | smollm2 and gemma2:2b are fastest; normal on CPU |
| Blank debate | Check browser console + backend terminal logs |

---

## 📦 Tech Stack

- **Backend**: Python, FastAPI, WebSockets, httpx, BeautifulSoup4
- **Frontend**: React 18, CSS3, Web Audio API
- **AI**: Ollama (local LLM runner)
- **Models**: gemma2:2b, llama3.2:3b, smollm2

---

## 💡 Example Topics

- "Social media does more harm than good"
- "Nuclear energy is the future of clean power"
- "Remote work is better than office work"
- "Artificial intelligence is a threat to humanity"
- "Cryptocurrency will replace traditional banking"
