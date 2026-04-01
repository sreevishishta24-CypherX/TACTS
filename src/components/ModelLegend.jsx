export default function ModelLegend({ models, status }) {
  const roleDescriptions = {
    proponent: "Argues strongly IN FAVOUR of the topic with evidence and passion.",
    critic: "Challenges the topic, finds flaws, and argues AGAINST with logic.",
    mediator: "Balances both sides, finds common ground, and delivers a verdict.",
  };

  return (
    <div className="model-legend">
      {Object.entries(models).map(([role, meta]) => {
        const st = status[role];
        const ready = st?.ready;

        return (
          <div key={role} className="legend-card" style={{ borderColor: meta.color }}>
            <div className="legend-header" style={{ background: meta.bg }}>
              <span className="legend-emoji">{meta.emoji}</span>
              <div>
                <div className="legend-name" style={{ color: meta.color }}>
                  {meta.name}
                </div>
                <div className="legend-model">{meta.label}</div>
              </div>
              <div
                className={`legend-status ${ready ? "ready" : "not-ready"}`}
                title={ready ? "Model ready" : "Model not found in Ollama"}
              >
                {ready !== undefined ? (ready ? "✓ Ready" : "✗ Not found") : "…"}
              </div>
            </div>
            <p className="legend-desc">{roleDescriptions[role]}</p>
          </div>
        );
      })}
    </div>
  );
}
