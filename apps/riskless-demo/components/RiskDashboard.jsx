import { useEffect, useState } from 'react';

export default function RiskDashboard({ data }) {
  const { user } = data;
  const [score, setScore] = useState(user.risk_score_initial);

  useEffect(() => {
    const target = user.risk_score_final;
    if (score >= target) return;
    const t = setTimeout(() => setScore((s) => Math.min(s + 1, target)), 40);
    return () => clearTimeout(t);
  }, [score, user.risk_score_final]);

  const color = score >= 70 ? '#ef4444' : score >= 50 ? '#f59e0b' : '#10b981';
  const pct = (score / 100) * 100;

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      <div className="panel md:col-span-1 flex flex-col items-center justify-center py-8">
        <div className="text-xs text-gray-500 uppercase tracking-widest mb-2">Risk Score</div>
        <div style={{ color, fontSize: '4rem', fontWeight: 700, lineHeight: 1 }}>{score}</div>
        <div className="w-full mt-4" style={{ background: '#1f2937', borderRadius: 4, height: 8 }}>
          <div style={{ width: `${pct}%`, background: color, height: 8, borderRadius: 4, transition: 'width 0.04s' }} />
        </div>
        <div className="mt-3">
          {score >= 70 ? <span className="badge-danger">HIGH RISK</span> : score >= 50 ? <span className="badge-warn">ELEVATED</span> : <span className="badge-safe">NORMAL</span>}
        </div>
      </div>

      <div className="panel md:col-span-2">
        <div className="text-xs text-gray-500 uppercase tracking-widest mb-4">User Profile</div>
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <div className="text-gray-500 text-xs">User ID</div>
            <div className="text-white font-mono">{user.user_id}</div>
          </div>
          <div>
            <div className="text-gray-500 text-xs">Detected At</div>
            <div className="text-white font-mono">10:42:00 UTC</div>
          </div>
          <div>
            <div className="text-gray-500 text-xs">Baseline Score</div>
            <div className="text-white font-mono">{user.risk_score_initial}</div>
          </div>
          <div>
            <div className="text-gray-500 text-xs">Current Score</div>
            <div style={{ color }} className="font-mono font-bold">{score}</div>
          </div>
        </div>
        <div className="mt-4">
          <div className="text-xs text-gray-500 uppercase tracking-widest mb-2">Active Signals</div>
          <div className="flex flex-wrap gap-2">
            {user.signals.map((s, i) => (
              <span key={i} className="badge-danger">{s}</span>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
