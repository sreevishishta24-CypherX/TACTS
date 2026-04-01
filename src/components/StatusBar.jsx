export default function StatusBar({ topic, phase, currentRound, currentSpeaker, models }) {
  const roundLabels = { 1: "Opening Statements", 2: "Rebuttals", 3: "Closing Arguments" };

  return (
    <div className="status-bar">
      <div className="status-topic">
        <span className="status-label">TOPIC</span>
        <span className="status-topic-text">"{topic}"</span>
      </div>

      <div className="status-indicators">
        <div className="status-rounds">
          {[1, 2, 3].map(r => (
            <div
              key={r}
              className={`round-dot ${currentRound >= r ? "done" : ""} ${currentRound === r && phase === "debating" ? "active" : ""}`}
            >
              <span>{r}</span>
            </div>
          ))}
        </div>

        {currentRound > 0 && (
          <span className="status-round-label">{roundLabels[currentRound]}</span>
        )}

        {currentSpeaker && models[currentSpeaker] && (
          <div className="status-speaker" style={{ color: models[currentSpeaker].color }}>
            <span className="speaking-dot" />
            {models[currentSpeaker].emoji} {models[currentSpeaker].name} speaking…
          </div>
        )}

        {phase === "done" && (
          <div className="status-done">🏁 Debate Complete</div>
        )}
      </div>
    </div>
  );
}
