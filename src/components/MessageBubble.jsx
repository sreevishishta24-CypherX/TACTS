import React from "react";

const AVATARS = {
  purple: "🧠",
  blue: "⚔️",
  orange: "⚖️",
};

const NAMES = {
  advocate: "The Advocate",
  critic: "The Critic",
  judge: "The Judge",
};

const MODEL_IDS = {
  advocate: "qwen2.5:0.5b",
  critic: "llama3.2:1b",
  judge: "smollm2:1.7b",
};

export default function MessageBubble({ message }) {
  const { role, color, content, isStreaming, round } = message;
  const isVerdict = role === "judge" && round > 0;

  return (
    <div className="message-bubble">
      <div className="bubble-header">
        <div className={`bubble-avatar ${color}`}>
          {AVATARS[color]}
        </div>
        <div className="bubble-meta">
          <span className={`bubble-name ${color}`}>
            {NAMES[role] || role}
          </span>
          <span className="bubble-model">{MODEL_IDS[role]}</span>
        </div>
        {round > 0 && (
          <span className="bubble-round">Round {round}</span>
        )}
      </div>

      <div className={`bubble-body ${color}${isVerdict ? " verdict" : ""}`}>
        {content}
        {isStreaming && <span className="typing-cursor" />}
      </div>
    </div>
  );
}
