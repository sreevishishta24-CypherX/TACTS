import React, { useState, useRef, useCallback, useEffect } from "react";
import "./styles/App.css";
import TopicInput from "./components/TopicInput";
import DebateArena from "./components/DebateArena";
import ModelCards from "./components/ModelCard";

const WS_URL = "ws://localhost:8000/ws/debate";

// Sound frequencies per model (Web Audio API)
const SOUND_FREQUENCIES = {
  advocate: 440,  // A4 — Purple
  critic: 330,    // E4 — Blue
  judge: 550,     // C#5 — Orange
};

function playTone(role, muted) {
  if (muted) return;
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.frequency.value = SOUND_FREQUENCIES[role] || 440;
    osc.type = "sine";
    gain.gain.setValueAtTime(0.1, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.3);
    osc.start(ctx.currentTime);
    osc.stop(ctx.currentTime + 0.3);
  } catch (e) {
    // Audio not available — silently ignore
  }
}

const COLOR_MAP = {
  advocate: "purple",
  critic: "blue",
  judge: "orange",
};

export default function App() {
  const [messages, setMessages] = useState([]);
  const [status, setStatus] = useState("Ready to debate.");
  const [isRunning, setIsRunning] = useState(false);
  const [isConnecting, setIsConnecting] = useState(false);
  const [isComplete, setIsComplete] = useState(false);
  const [activeRole, setActiveRole] = useState(null);
  const [muted, setMuted] = useState(false);
  const [context, setContext] = useState("");
  const [currentTopic, setCurrentTopic] = useState("");

  const wsRef = useRef(null);
  const streamingIdxRef = useRef(null); // index of the currently streaming message

  const closeWs = useCallback(() => {
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
  }, []);

  const handleStop = useCallback(() => {
    closeWs();
    setIsRunning(false);
    setIsConnecting(false);
    setActiveRole(null);
    setStatus("Debate stopped.");
  }, [closeWs]);

  const handleStart = useCallback((topic, rounds = 3) => {
    // Reset state
    setMessages([]);
    setContext("");
    setIsComplete(false);
    setActiveRole(null);
    setCurrentTopic(topic);
    setIsConnecting(true);
    setStatus("Connecting to debate server…");

    closeWs();
    const ws = new WebSocket(WS_URL);
    wsRef.current = ws;

    ws.onopen = () => {
      setIsConnecting(false);
      setIsRunning(true);
      setStatus("Connected. Researching topic…");
      ws.send(JSON.stringify({ topic, rounds }));
    };

    ws.onmessage = (evt) => {
      let data;
      try { data = JSON.parse(evt.data); } catch { return; }

      switch (data.type) {
        case "status":
          setStatus(data.message);
          break;

        case "context":
          setContext(data.content || "");
          break;

        case "message_start": {
          // New speaker begins — create a new message entry
          const color = COLOR_MAP[data.role] || "purple";
          playTone(data.role, muted);
          setActiveRole(data.role);
          setMessages((prev) => {
            const newMsg = {
              role: data.role,
              name: data.name,
              color,
              content: "",
              isStreaming: true,
              round: data.round,
            };
            streamingIdxRef.current = prev.length;
            return [...prev, newMsg];
          });
          break;
        }

        case "token": {
          // Append token to the currently streaming message
          const idx = streamingIdxRef.current;
          if (idx === null) break;
          setMessages((prev) => {
            const updated = [...prev];
            if (updated[idx]) {
              updated[idx] = {
                ...updated[idx],
                content: updated[idx].content + data.content,
              };
            }
            return updated;
          });
          break;
        }

        case "message_end": {
          // Finalize the streaming message
          const idx = streamingIdxRef.current;
          if (idx !== null) {
            setMessages((prev) => {
              const updated = [...prev];
              if (updated[idx]) {
                updated[idx] = { ...updated[idx], isStreaming: false };
              }
              return updated;
            });
            streamingIdxRef.current = null;
          }
          setActiveRole(null);
          break;
        }

        case "done":
          setIsRunning(false);
          setIsComplete(true);
          setActiveRole(null);
          setStatus("Debate complete!");
          closeWs();
          break;

        case "error":
          setStatus(`⚠️ ${data.message}`);
          break;

        default:
          break;
      }
    };

    ws.onerror = () => {
      setStatus("❌ Connection error. Is the backend running on port 8000?");
      setIsRunning(false);
      setIsConnecting(false);
    };

    ws.onclose = () => {
      if (isRunning) {
        setStatus("Connection closed.");
        setIsRunning(false);
      }
      setIsConnecting(false);
    };
  }, [closeWs, muted, isRunning]);

  // Cleanup on unmount
  useEffect(() => () => closeWs(), [closeWs]);

  return (
    <div className="app">
      {/* ── Header ── */}
      <header className="app-header">
        <div>
          <div className="header-title">⚡ AI DEBATE ARENA</div>
          <div className="header-subtitle">Three Models · One Topic · No Mercy</div>
        </div>
        <div className="header-controls">
          <button
            className="mute-btn"
            onClick={() => setMuted((m) => !m)}
            title={muted ? "Unmute sounds" : "Mute sounds"}
          >
            {muted ? "🔇" : "🔔"}
          </button>
        </div>
      </header>

      {/* ── Model Status Cards ── */}
      <ModelCards activeRole={activeRole} />

      {/* ── Topic Input ── */}
      <TopicInput
        onStart={handleStart}
        onStop={handleStop}
        isRunning={isRunning}
        isConnecting={isConnecting}
      />

      {/* ── Scraped Context Panel ── */}
      {context && (
        <div className="context-panel">
          <span className="context-badge">🌐 WEB RESEARCH</span>
          <p className="context-text">{context}</p>
        </div>
      )}

      {/* ── Status Bar ── */}
      <div className="status-bar">
        <div className={`status-dot ${isRunning ? "active" : ""}`} />
        <span className="status-text">{status}</span>
      </div>

      {/* ── Debate Messages ── */}
      <DebateArena
        messages={messages}
        isComplete={isComplete}
        topic={currentTopic}
      />
    </div>
  );
}
