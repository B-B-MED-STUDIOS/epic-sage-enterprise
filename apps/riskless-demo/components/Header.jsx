export default function Header({ activeStep, onStep }) {
  const steps = [
    { id: 0, label: 'Risk Dashboard' },
    { id: 1, label: 'Behaviour Timeline' },
    { id: 2, label: 'EPIC Reasoning' },
    { id: 3, label: 'S.A.G.E Governance' },
    { id: 4, label: 'EPIC.OS Agents' },
    { id: 5, label: 'Audit Trail' },
  ];

  return (
    <header style={{ borderBottom: '1px solid #1f2937', background: '#0a0e1a' }} className="px-6 py-4">
      <div className="flex items-center justify-between mb-4">
        <div>
          <div className="text-xs text-blue-400 font-mono tracking-widest uppercase mb-1">BUILTBY M.E.D</div>
          <div className="text-xl font-bold text-white">Riskless</div>
          <div className="text-xs text-gray-500">Sovereign Harm-Minimisation Infrastructure</div>
        </div>
        <div className="text-right">
          <div className="badge-danger">LIVE DEMO</div>
          <div className="text-xs text-gray-500 mt-1">Session: 2026-04-01 10:42 UTC</div>
        </div>
      </div>
      <nav className="flex gap-1 flex-wrap">
        {steps.map((s) => (
          <button
            key={s.id}
            onClick={() => onStep(s.id)}
            className={`px-3 py-1.5 rounded text-xs font-mono transition-all ${
              activeStep === s.id
                ? 'bg-blue-600 text-white'
                : 'text-gray-400 hover:text-white hover:bg-gray-800'
            }`}
          >
            {s.id + 1}. {s.label}
          </button>
        ))}
      </nav>
    </header>
  );
}
