export default function BehaviourTimeline({ data }) {
  const { timeline } = data;
  const typeStyle = { neutral: 'text-gray-400', warn: 'text-yellow-400', danger: 'text-red-400' };
  const dotStyle  = { neutral: '#6b7280',        warn: '#f59e0b',         danger: '#ef4444' };

  return (
    <div className="panel">
      <div className="text-xs text-gray-500 uppercase tracking-widest mb-6">Session Behaviour Timeline — U-10492</div>
      <div className="relative">
        <div style={{ position: 'absolute', left: 7, top: 0, bottom: 0, width: 2, background: '#1f2937' }} />
        <div className="space-y-5">
          {timeline.map((e, i) => (
            <div key={i} className="flex items-start gap-4 relative">
              <div style={{ width: 16, height: 16, borderRadius: '50%', background: dotStyle[e.type], flexShrink: 0, marginTop: 2, zIndex: 1 }} />
              <div>
                <div className="text-xs text-gray-500 font-mono">{e.time}</div>
                <div className={`text-sm font-mono ${typeStyle[e.type]}`}>{e.event}</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
