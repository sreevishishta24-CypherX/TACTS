import React, { useState } from "react";

const EXAMPLE_TOPICS = [
  "AI will replace all human jobs",
  "Social media does more harm than good",
  "Nuclear energy is the future of clean power",
  "Remote work is better than office work",
  "Cryptocurrency will replace traditional banking",
];

export default function TopicInput({ onStart, onStop, isRunning, isConnecting }) {
  const [topic, setTopic] = useState("");
  const [rounds, setRounds] = useState(3);

  const handleStart = () => {
    if (topic.trim()) onStart(topic.trim(), rounds);
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !isRunning && !isConnecting && topic.trim()) {
      handleStart();
    }
  };

  const pickRandom = () => {
    const random = EXAMPLE_TOPICS[Math.floor(Math.random() * EXAMPLE_TOPICS.length)];
    setTopic(random);
  };

  return (
    <div className="topic-section">
      <div className="topic-input-wrap">
        <label className="topic-label">Debate Topic</label>
        <input
          className="topic-input"
          type="text"
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder='Enter a topic… or click "Random"'
          disabled={isRunning || isConnecting}
        />
      </div>

      <div className="rounds-select-wrap">
        <label className="rounds-label">Rounds</label>
        <input
          className="rounds-input"
          type="number"
          min="1"
          max="20"
          value={rounds}
          onChange={(e) => setRounds(Math.max(1, parseInt(e.target.value) || 1))}
          disabled={isRunning || isConnecting}
        />
      </div>

      <button
        className="mute-btn"
        onClick={pickRandom}
        disabled={isRunning || isConnecting}
        title="Random topic"
      >
        🎲
      </button>

      {isRunning ? (
        <button className="stop-btn" onClick={onStop}>
          STOP
        </button>
      ) : (
        <button
          className="start-btn"
          onClick={handleStart}
          disabled={!topic.trim() || isConnecting}
        >
          {isConnecting ? "CONNECTING…" : "START DEBATE"}
        </button>
      )}
    </div>
  );
}
