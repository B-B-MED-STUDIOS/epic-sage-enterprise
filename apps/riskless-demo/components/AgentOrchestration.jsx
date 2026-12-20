export default function AgentOrchestration({ data }) {
  const { agents } = data;

  return (
    <div className="panel">
      <div className="mb-6">
        <div className="text-xs text-blue-400 uppercase tracking-widest">EPIC.OS</div>
        <div className="text-lg font-bold text-white mt-1">Multi-Agent Orchestration</div>
        <div className="text-xs text-gray-500 mt-1">Decision D-8891 — Execution chain</div>
      </div>

      <div className="space-y-3">
        {agents.map((agent, i) => (
          <div key={i} className="flex items-center gap-4" style={{ background: '#0a0e1a', border: '1px solid #1f2937', borderRadius: 6, padding: '1rem' }}>
            <div style={{ width: 32, height: 32, borderRadius: '50%', background: '#064e3b', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
              <span style={{ color: '#10b981', fontSize: 14 }}>✓</span>
            </div>
            <div className="flex-1">
              <div className="text-sm font-bold text-white">{agent.label}</div>
              <div className="text-xs text-gray-500 font-mono">{agent.detail}</div>
            </div>
            <span className="badge-safe">{agent.status}</span>
          </div>
        ))}
      </div>

      <div className="mt-6 p-3 rounded text-center" style={{ background: '#0a0e1a', border: '1px solid #064e3b' }}>
        <span className="text-xs text-green-400 font-mono uppercase tracking-widest">All agents resolved — Decision D-8891 complete</span>
      </div>
    </div>
  );
}
