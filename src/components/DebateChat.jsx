import { useEffect, useRef } from "react";

export default function DebateChat({ messages, models, currentSpeaker }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  return (
    <div className="debate-chat">
      <div className="chat-messages">
        {messages.map((msg) => {
          if (msg.type === "context") {
            return (
              <div key={msg.id} className="context-card">
                <div className="context-header">
                  <span>🔍</span>
                  <span>Research Context</span>
                </div>
                <p className="context-topic">Topic: <strong>{msg.topic}</strong></p>
                <p className="context-text">{msg.text}</p>
              </div>
            );
          }

          if (msg.type === "round_header") {
            const labels = {
              1: "Opening Statements",
              2: "Rebuttals",
              3: "Closing Arguments",
            };
            return (
              <div key={msg.id} className="round-divider">
                <div className="round-line" />
                <div className="round-badge">
                  <span>Round {msg.round}</span>
                  <span className="round-label">{labels[msg.round]}</span>
                </div>
                <div className="round-line" />
              </div>
            );
          }

          if (msg.type === "message") {
            const meta = models[msg.role];
            const isRight = msg.role === "critic";
            const isCenter = msg.role === "mediator";

            return (
              <div
                key={msg.id}
                className={`message-row ${isRight ? "row-right" : isCenter ? "row-center" : "row-left"}`}
              >
                {!isRight && (
                  <div
                    className="avatar"
                    style={{ background: meta.bg, borderColor: meta.color }}
                  >
                    <span>{meta.emoji}</span>
                  </div>
                )}

                <div className={`bubble-wrapper ${isCenter ? "center-wrapper" : ""}`}>
                  <div className="bubble-meta">
                    <span className="speaker-name" style={{ color: meta.color }}>
                      {meta.name}
                    </span>
                    <span className="speaker-model">{meta.label}</span>
                    <span className="speaker-round">R{msg.round}</span>
                  </div>

                  <div
                    className={`bubble ${msg.streaming ? "streaming" : ""}`}
                    style={{
                      borderColor: meta.color,
                      background: msg.streaming
                        ? `linear-gradient(135deg, ${meta.bg}, #111)`
                        : meta.bg,
                      boxShadow: msg.streaming ? `0 0 20px ${meta.color}44` : "none",
                    }}
                  >
                    <p className="bubble-text">
                      {msg.text || <span className="typing-dot">●</span>}
                    </p>
                    {msg.streaming && (
                      <span className="cursor-blink" style={{ color: meta.color }}>▌</span>
                    )}
                  </div>
                </div>

                {isRight && (
                  <div
                    className="avatar"
                    style={{ background: meta.bg, borderColor: meta.color }}
                  >
                    <span>{meta.emoji}</span>
                  </div>
                )}
              </div>
            );
          }

          return null;
        })}
        <div ref={bottomRef} />
      </div>
    </div>
  );
}
