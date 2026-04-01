import React from "react";

const MODELS = [
  {
    key: "advocate",
    color: "purple",
    avatar: "🧠",
    name: "gemma2:2b",
    role: "The Advocate",
  },
  {
    key: "critic",
    color: "blue",
    avatar: "⚔️",
    name: "llama3.2:3b",
    role: "The Critic",
  },
  {
    key: "judge",
    color: "orange",
    avatar: "⚖️",
    name: "smollm2",
    role: "The Judge",
  },
];

export default function ModelCards({ activeRole }) {
  return (
    <div className="model-cards">
      {MODELS.map((m) => {
        const isActive = activeRole === m.key;
        return (
          <div
            key={m.key}
            className={`model-card ${m.color}${isActive ? " active" : ""}`}
          >
            <div className={`model-avatar ${m.color}`}>{m.avatar}</div>
            <div className="model-info">
              <div className={`model-name ${m.color}`}>{m.name}</div>
              <div className="model-role">{m.role}</div>
            </div>
            <div className="model-status">
              {isActive ? "💬" : "💤"}
            </div>
          </div>
        );
      })}
    </div>
  );
}
