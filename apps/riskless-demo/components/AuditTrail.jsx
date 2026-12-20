export default function AuditTrail({ data }) {
  const { audit_log } = data;

  const agentColor = {
    IntelligenceAgent: '#3b82f6',
    GovernanceAgent:   '#f59e0b',
    NotificationAgent: '#8b5cf6',
    AuditAgent:        '#10b981',
  };

  return (
    <div className="panel">
      <div className="flex items-center justify-between mb-6">
        <div>
          <div className="text-xs text-green-400 uppercase tracking-widest">Audit Trail</div>
          <div className="text-lg font-bold text-white mt-1">Immutable Event Log</div>
          <div className="text-xs text-gray-500 mt-1">Decision D-8891 — {audit_log.length} entries</div>
        </div>
        <span className="badge-safe">SOVEREIGN</span>
      </div>

      <div className="overflow-x-auto">
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.75rem', fontFamily: 'monospace' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid #374151' }}>
              {['Timestamp', 'Agent', 'Action', 'Decision', 'Status'].map((h) => (
                <th key={h} style={{ padding: '8px 12px', textAlign: 'left', color: '#6b7280', fontWeight: 600 }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {audit_log.map((entry, i) => (
              <tr key={i} style={{ borderBottom: '1px solid #1f2937' }}>
                <td style={{ padding: '10px 12px', color: '#9ca3af' }}>{entry.timestamp.replace('T', ' ').replace('Z', '')}</td>
                <td style={{ padding: '10px 12px' }}>
                  <span style={{ color: agentColor[entry.agent] || '#fff' }}>{entry.agent}</span>
                </td>
                <td style={{ padding: '10px 12px', color: '#f9fafb' }}>{entry.action}</td>
                <td style={{ padding: '10px 12px', color: '#93c5fd' }}>{entry.decision_id}</td>
                <td style={{ padding: '10px 12px' }}><span className="badge-safe">{entry.status}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
