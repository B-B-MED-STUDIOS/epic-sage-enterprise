export default function SAGEGovernance({ data }) {
  const { sage_enforcement: s } = data;

  return (
    <div className="panel">
      <div className="flex items-center justify-between mb-6">
        <div>
          <div className="text-xs text-yellow-400 uppercase tracking-widest">S.A.G.E Governance Engine</div>
          <div className="text-lg font-bold text-white mt-1">Enforcement Decision</div>
        </div>
        <span className="badge-safe">ENFORCED</span>
      </div>

      <div className="space-y-3">
        {[
          { label: 'Applicable Policy', value: s.policy },
          { label: 'Rule Triggered',   value: s.rule },
          { label: 'Enforcement Action', value: s.action },
          { label: 'Compliance Status', value: s.compliance },
        ].map((row, i) => (
          <div key={i} style={{ display: 'flex', borderBottom: '1px solid #1f2937', paddingBottom: '0.75rem' }}>
            <div className="text-xs text-gray-500 font-mono" style={{ width: '40%' }}>{row.label}</div>
            <div className="text-sm text-white font-mono" style={{ width: '60%' }}>
              {row.label === 'Compliance Status' ? (
                <span className="badge-safe">{row.value}</span>
              ) : row.label === 'Enforcement Action' ? (
                <span className="badge-danger">{row.value}</span>
              ) : (
                row.value
              )}
            </div>
          </div>
        ))}
      </div>

      <div className="mt-6 p-4 rounded" style={{ background: '#0a0e1a', border: '1px solid #1f2937' }}>
        <div className="text-xs text-gray-500 mb-2">Sovereign Rationale</div>
        <p className="text-sm text-gray-300 font-mono leading-relaxed">
          Policy Section 4.2 mandates protective action when risk score exceeds threshold 70 with concurrent loss-chasing and spend velocity signals present. A 72-hour lock has been enforced. This action is logged, immutable, and regulator-readable.
        </p>
      </div>
    </div>
  );
}
