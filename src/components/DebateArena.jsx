import React, { useEffect, useRef } from "react";
import MessageBubble from "./MessageBubble";

export default function DebateArena({ messages, isComplete, topic }) {
  const bottomRef = useRef(null);

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  if (messages.length === 0) {
    return (
      <div className="debate-arena">
        <div className="empty-state">
          <div className="empty-icon">🎭</div>
          <div className="empty-title">DEBATE ARENA</div>
          <div className="empty-sub">
            Enter a topic above and click{" "}
            <strong>START DEBATE</strong>.
            <br />
            Three AI models will argue, critique, and judge in real time.
            <br />
            <br />
            🟣 Advocate &nbsp;·&nbsp; 🔵 Critic &nbsp;·&nbsp; 🟠 Judge
          </div>
        </div>
      </div>
    );
  }

  // Group messages by round for dividers
  let lastRound = -1;

  return (
    <div className="debate-arena">
      {messages.map((msg, idx) => {
        const showDivider = msg.round > 0 && msg.round !== lastRound;
        if (showDivider) lastRound = msg.round;

        return (
          <React.Fragment key={idx}>
            {showDivider && (
              <div className="round-divider">
                <span className="round-label">Round {msg.round}</span>
              </div>
            )}
            <MessageBubble message={msg} />
          </React.Fragment>
        );
      })}

      {isComplete && (
        <div className="debate-complete">
          <div className="complete-icon">🏆</div>
          <div className="complete-title">DEBATE COMPLETE</div>
          <div className="complete-sub">
            Topic: "{topic}"
          </div>
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  );
}
