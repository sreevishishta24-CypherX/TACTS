import { useState } from "react";

const EXAMPLE_TOPICS = [
  "AI will replace human jobs",
  "Social media does more harm than good",
  "Space exploration should be prioritized over ocean exploration",
  "Universal Basic Income is beneficial for society",
  "Nuclear energy is the future of clean power",
];

export default function TopicInput({ onStart, disabled }) {
  const [topic, setTopic] = useState("");

  const handleSubmit = () => {
    const t = topic.trim();
    if (t.length < 5) return;
    onStart(t);
  };

  const handleKey = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const useSuggestion = (s) => {
    setTopic(s);
  };

  return (
    <div className="topic-input-section">
      <div className="topic-input-box">
        <textarea
          className="topic-textarea"
          placeholder="Enter a debate topic… e.g. 'AI will replace human jobs'"
          value={topic}
          onChange={e => setTopic(e.target.value)}
          onKeyDown={handleKey}
          disabled={disabled}
          maxLength={300}
          rows={2}
        />
        <button
          className="btn-start"
          onClick={handleSubmit}
          disabled={disabled || topic.trim().length < 5}
        >
          <span>Start Debate</span>
          <span className="btn-arrow">→</span>
        </button>
      </div>

      <div className="suggestions">
        <span className="suggestions-label">Try:</span>
        {EXAMPLE_TOPICS.map((s, i) => (
          <button
            key={i}
            className="suggestion-chip"
            onClick={() => useSuggestion(s)}
            disabled={disabled}
          >
            {s}
          </button>
        ))}
      </div>
    </div>
  );
}
