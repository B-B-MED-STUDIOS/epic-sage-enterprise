export default function EPICReasoning({ data }) {
  const { epic_decision: d } = data;
  const confPct = Math.round(d.confidence * 100);

  return (
    <div className="panel">
      <div className="flex items-center justify-between mb-6">
        <div>
          <div className="text-xs text-blue-400 uppercase tracking-widest">EPIC Intelligence Engine</div>
          <div className="text-lg font-bold text-white mt-1">Reasoning Output</div>
        </div>
        <span className="badge-blue">Decision ID: {d.decision_id}</span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div style={{ background: '#0a0e1a', border: '1px solid #7f1d1d', borderRadius: 6, padding: '1rem' }}>
          <div className="text-xs text-gray-500 mb-1">Classification</div>
          <div className="badge-danger text-sm">{d.classification}</div>
        </div>
        <div style={{ background: '#0a0e1a', border: '1px solid #1f2937', borderRadius: 6, padding: '1rem' }}>
          <div className="text-xs text-gray-500 mb-1">Confidence</div>
          <div className="text-white font-bold text-lg">{confPct}%</div>
          <div style={{ height: 4, background: '#1f2937', borderRadius: 2, marginTop: 6 }}>
            <div style={{ width: `${confPct}%`, height: 4, background: '#3b82f6', borderRadius: 2 }} />
          </div>
        </div>
        <div style={{ background: '#0a0e1a', border: '1px solid #064e3b', borderRadius: 6, padding: '1rem' }}>
          <div className="text-xs text-gray-500 mb-1">Recommendation</div>
          <div className="badge-danger text-sm">{d.recommendation}</div>
        </div>
      </div>

      <div>
        <div className="text-xs text-gray-500 uppercase tracking-widest mb-3">Rationale</div>
        <div className="space-y-2">
          {d.rationale.map((r, i) => (
            <div key={i} className="flex items-center gap-3" style={{ background: '#0a0e1a', border: '1px solid #1f2937', borderRadius: 4, padding: '0.75rem 1rem' }}>
              <div style={{ width: 6, height: 6, borderRadius: '50%', background: '#ef4444', flexShrink: 0 }} />
              <span className="text-sm text-gray-300 font-mono">{r}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
