import { useState, useEffect, useRef } from "react";
import TopicInput from "./components/TopicInput";
import DebateChat from "./components/DebateChat";
import ModelLegend from "./components/ModelLegend";
import StatusBar from "./components/StatusBar";

const API_BASE = "http://localhost:8000";
const WS_BASE = "ws://localhost:8000";

const MODEL_META = {
  proponent: { name: "Proponent", color: "#a855f7", bg: "#1a0a2e", label: "gemma2:2b", emoji: "🟣" },
  critic:    { name: "Critic",    color: "#3b82f6", bg: "#0a1628", label: "llama3.2:3b", emoji: "🔵" },
  mediator:  { name: "Mediator",  color: "#10b981", bg: "#0a2018", label: "smollm2", emoji: "🟢" },
};

export default function App() {
  const [phase, setPhase] = useState("idle"); // idle | scraping | debating | done | error
  const [topic, setTopic] = useState("");
  const [messages, setMessages] = useState([]);
  const [currentSpeaker, setCurrentSpeaker] = useState(null);
  const [currentRound, setCurrentRound] = useState(0);
  const [errorMsg, setErrorMsg] = useState("");
  const [modelStatus, setModelStatus] = useState({});
  const wsRef = useRef(null);
  const debateIdRef = useRef(null);

  // Check model availability on mount
  useEffect(() => {
    fetch(`${API_BASE}/models/status`)
      .then(r => r.json())
      .then(setModelStatus)
      .catch(() => {});
  }, []);

  const startDebate = async (inputTopic) => {
    setTopic(inputTopic);
    setMessages([]);
    setCurrentSpeaker(null);
    setCurrentRound(0);
    setErrorMsg("");
    setPhase("scraping");

    try {
      const res = await fetch(`${API_BASE}/debate/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic: inputTopic }),
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Failed to start debate");
      }
      const data = await res.json();
      debateIdRef.current = data.debate_id;

      // Add context message
      setMessages([{
        id: "context",
        type: "context",
        text: data.context_preview,
        topic: data.topic,
      }]);

      connectWebSocket(data.debate_id);
    } catch (e) {
      setErrorMsg(e.message);
      setPhase("error");
    }
  };

  const connectWebSocket = (debateId) => {
    setPhase("debating");
    const ws = new WebSocket(`${WS_BASE}/debate/ws/${debateId}`);
    wsRef.current = ws;

    ws.onmessage = (e) => {
      const event = JSON.parse(e.data);
      handleEvent(event);
    };

    ws.onerror = () => {
      setErrorMsg("WebSocket connection failed.");
      setPhase("error");
    };

    ws.onclose = () => {
      if (phase === "debating") setPhase("done");
    };
  };

  const handleEvent = (event) => {
    switch (event.type) {
      case "round_start":
        setCurrentRound(event.round);
        setMessages(prev => [...prev, {
          id: `round-${event.round}`,
          type: "round_header",
          round: event.round,
        }]);
        break;

      case "start_turn":
        setCurrentSpeaker(event.role);
        setMessages(prev => [...prev, {
          id: `msg-${event.role}-${event.round}-${Date.now()}`,
          type: "message",
          role: event.role,
          round: event.round,
          text: "",
          streaming: true,
        }]);
        break;

      case "token":
        setMessages(prev => {
          const next = [...prev];
          // Find the last streaming message for this role
          for (let i = next.length - 1; i >= 0; i--) {
            if (next[i].type === "message" && next[i].role === event.role && next[i].streaming) {
              next[i] = { ...next[i], text: next[i].text + event.token };
              break;
            }
          }
          return next;
        });
        break;

      case "end_turn":
        setCurrentSpeaker(null);
        setMessages(prev => {
          const next = [...prev];
          for (let i = next.length - 1; i >= 0; i--) {
            if (next[i].type === "message" && next[i].role === event.role && next[i].streaming) {
              next[i] = { ...next[i], text: event.text, streaming: false };
              break;
            }
          }
          return next;
        });
        break;

      case "debate_end":
        setPhase("done");
        setCurrentSpeaker(null);
        wsRef.current?.close();
        break;

      case "error":
        setErrorMsg(event.message);
        setPhase("error");
        break;

      default:
        break;
    }
  };

  const resetDebate = () => {
    wsRef.current?.close();
    setPhase("idle");
    setMessages([]);
    setTopic("");
    setCurrentSpeaker(null);
    setCurrentRound(0);
    setErrorMsg("");
  };

  return (
    <div className="app">
      <header className="header">
        <div className="header-inner">
          <div className="logo">
            <span className="logo-icon">⚡</span>
            <span className="logo-text">DebateForge</span>
            <span className="logo-sub">AI · 3 Models · Live</span>
          </div>
          {phase !== "idle" && (
            <button className="btn-reset" onClick={resetDebate}>New Debate</button>
          )}
        </div>
      </header>

      <main className="main">
        {phase === "idle" && (
          <div className="landing">
            <div className="landing-hero">
              <h1 className="hero-title">
                Three Minds.<br />
                <span className="hero-accent">One Truth.</span>
              </h1>
              <p className="hero-desc">
                Enter any topic and watch three AI models — a Proponent, a Critic,
                and a Mediator — debate it live using real-time web research.
              </p>
            </div>
            <ModelLegend models={MODEL_META} status={modelStatus} />
            <TopicInput onStart={startDebate} disabled={false} />
          </div>
        )}

        {phase === "scraping" && (
          <div className="loading-screen">
            <div className="spinner" />
            <p className="loading-text">🔍 Researching topic across the web…</p>
            <p className="loading-sub">Gathering facts for the debate</p>
          </div>
        )}

        {(phase === "debating" || phase === "done") && (
          <div className="debate-layout">
            <StatusBar
              topic={topic}
              phase={phase}
              currentRound={currentRound}
              currentSpeaker={currentSpeaker}
              models={MODEL_META}
            />
            <DebateChat
              messages={messages}
              models={MODEL_META}
              currentSpeaker={currentSpeaker}
            />
          </div>
        )}

        {phase === "error" && (
          <div className="error-screen">
            <div className="error-card">
              <span className="error-icon">⚠️</span>
              <h2>Debate Failed</h2>
              <p>{errorMsg}</p>
              <p className="error-hint">
                Make sure Ollama is running and all three models are pulled.
              </p>
              <button className="btn-primary" onClick={resetDebate}>Try Again</button>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
