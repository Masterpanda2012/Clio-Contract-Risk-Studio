import { useEffect, useState } from "react";

type RiskTier = "low" | "medium" | "high";

type NegotiationHint = {
  label: string;
  suggested_language: string;
  rationale: string;
};

type ClauseCard = {
  id: string;
  heading: string;
  clause_type: string;
  original_text: string;
  plain_english: string;
  risk_tier: RiskTier;
  risk_score: number;
  risk_signals: string[];
  anchor: { start_offset: number; end_offset: number; excerpt: string };
  negotiation: NegotiationHint | null;
};

type AnalyzeResult = {
  title: string;
  clause_count: number;
  high_risk_count: number;
  medium_risk_count: number;
  low_risk_count: number;
  overall_risk: RiskTier;
  clauses: ClauseCard[];
  heat_map: { id: string; heading: string; risk_tier: string; risk_score: number }[];
  disclaimer: string;
};

type DemoContract = {
  id: string;
  title: string;
  matter_hint: string;
  text: string;
};

export default function App() {
  const [demos, setDemos] = useState<DemoContract[]>([]);
  const [title, setTitle] = useState("");
  const [text, setText] = useState("");
  const [result, setResult] = useState<AnalyzeResult | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/demos")
      .then((r) => r.json())
      .then(setDemos)
      .catch(() => {});
  }, []);

  const loadDemo = (d: DemoContract) => {
    setTitle(d.title);
    setText(d.text);
    setResult(null);
    setSelectedId(null);
    setError(null);
  };

  const analyze = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: title || undefined, text }),
      });
      if (!res.ok) throw new Error(await res.text());
      const data: AnalyzeResult = await res.json();
      setResult(data);
      setSelectedId(data.clauses[0]?.id ?? null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Request failed");
    } finally {
      setLoading(false);
    }
  };

  const selected =
    result?.clauses.find((c) => c.id === selectedId) ?? result?.clauses[0] ?? null;

  return (
    <div className="app">
      <header>
        <h1>Contract Risk Studio</h1>
        <p>
          Clio-inspired first-pass review — clause split, plain English, risk heat map, negotiation hints
        </p>
      </header>

      <div className="disclaimer">
        Demo tool for portfolio outreach. Not legal advice. Every clause needs human attorney review.
      </div>

      <div className="panel">
        <label htmlFor="title">Matter title</label>
        <input
          id="title"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="e.g. Vendor MSA — Acme / Northwind"
        />
        <label htmlFor="contract" style={{ marginTop: "0.75rem" }}>
          Contract text
        </label>
        <textarea
          id="contract"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Paste agreement text…"
        />
        <div className="row">
          <button type="button" className="primary" disabled={!text.trim() || loading} onClick={analyze}>
            {loading ? "Analyzing…" : "Analyze contract"}
          </button>
          {demos.map((d) => (
            <button key={d.id} type="button" className="demo" onClick={() => loadDemo(d)} title={d.matter_hint}>
              Load: {d.id}
            </button>
          ))}
        </div>
        {error && <p className="error">{error}</p>}
      </div>

      {result && (
        <>
          <div className="summary-bar">
            <div className="stat">
              <strong>{result.clause_count}</strong>
              <span>Clauses</span>
            </div>
            <div className="stat">
              <strong style={{ color: "var(--high)" }}>{result.high_risk_count}</strong>
              <span>High risk</span>
            </div>
            <div className="stat">
              <strong style={{ color: "var(--med)" }}>{result.medium_risk_count}</strong>
              <span>Medium</span>
            </div>
            <div className="stat">
              <strong style={{ color: "var(--low)" }}>{result.low_risk_count}</strong>
              <span>Low</span>
            </div>
            <div className="stat">
              <strong className={`badge ${result.overall_risk}`}>{result.overall_risk}</strong>
              <span>Overall</span>
            </div>
          </div>

          <div className="heat-strip" title="Risk heat map (left to right = document order)">
            {result.heat_map.map((h) => (
              <div
                key={h.id}
                className={`heat-cell ${h.risk_tier}`}
                title={`${h.heading} — ${h.risk_score}`}
              />
            ))}
          </div>

          <div className="split">
            <div className="panel">
              <h3 style={{ margin: "0 0 0.5rem", fontSize: "0.85rem" }}>Clauses</h3>
              <div className="clause-list">
                {result.clauses.map((c) => (
                  <button
                    key={c.id}
                    type="button"
                    className={`clause-btn risk-${c.risk_tier} ${selected?.id === c.id ? "active" : ""}`}
                    onClick={() => setSelectedId(c.id)}
                  >
                    <span className="score">{c.risk_score}</span>
                    {c.heading.slice(0, 42)}
                  </button>
                ))}
              </div>
            </div>

            {selected && (
              <div className="panel detail">
                <h2>{selected.heading}</h2>
                <span className={`badge ${selected.risk_tier}`}>{selected.risk_tier} risk</span>
                <span className="badge" style={{ background: "#eee" }}>
                  {selected.clause_type}
                </span>

                <div className="block">
                  <h3>Plain English</h3>
                  <p className="plain">{selected.plain_english}</p>
                </div>

                <div className="block">
                  <h3>Risk signals</h3>
                  <ul className="signals">
                    {selected.risk_signals.map((s, i) => (
                      <li key={i}>{s}</li>
                    ))}
                  </ul>
                </div>

                <div className="block">
                  <h3>Original</h3>
                  <div className="original">{selected.original_text}</div>
                  <cite>
                    chars {selected.anchor.start_offset}–{selected.anchor.end_offset}
                  </cite>
                </div>

                {selected.negotiation && (
                  <div className="block negotiation">
                    <h3>Suggested alternative — {selected.negotiation.label}</h3>
                    <p>{selected.negotiation.rationale}</p>
                    <pre>{selected.negotiation.suggested_language}</pre>
                  </div>
                )}
              </div>
            )}
          </div>

          <p className="muted" style={{ marginTop: "1rem" }}>
            {result.disclaimer}
          </p>
        </>
      )}
    </div>
  );
}
