import { useEffect, useState } from "react";
import { api } from "@/lib/api";

const Stat = ({ label, value, accent }) => (
  <div className="border border-bbm-border p-5 bg-bbm-surface">
    <div className="font-mono text-[10px] tracking-meta text-bbm-sub mb-2">{label}</div>
    <div className={`font-mono text-2xl ${accent ? "text-bbm-accent" : "text-bbm-text"}`}>{value}</div>
  </div>
);

const EpicConsole = () => {
  const [data, setData] = useState(null);
  const [tick, setTick] = useState(0);

  useEffect(() => {
    let mounted = true;
    const fetchData = async () => {
      try {
        const res = await api.get("/epic/metrics");
        if (mounted) setData(res.data);
      } catch (e) {
        // silent
      }
    };
    fetchData();
    const id = setInterval(() => { setTick((t) => t + 1); fetchData(); }, 4000);
    return () => { mounted = false; clearInterval(id); };
  }, []);

  return (
    <div data-testid="demo-epic-console" className="border border-bbm-border bg-bbm-bg">
      <div className="flex items-center justify-between border-b border-bbm-border px-5 py-3">
        <div className="flex items-center gap-3">
          <span className="inline-block w-2 h-2 rounded-full bg-bbm-accent bbm-pulse" />
          <span className="font-mono text-[11px] tracking-meta text-bbm-text">EPIC™ CONSOLE · SIMULATED</span>
          <span className="font-mono text-[10px] tracking-meta text-bbm-sub">tick {tick}</span>
        </div>
        <div className="font-mono text-[10px] tracking-meta text-bbm-sub">
          {data ? new Date(data.timestamp).toLocaleTimeString() : "—"}
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-px bg-bbm-border">
        <Stat label="SYS.AUTH" value={data?.sys_auth || "—"} accent />
        <Stat label="UPTIME · DAYS" value={data?.uptime_days || "—"} />
        <Stat label="p95 LATENCY · MS" value={data?.p95_latency_ms || "—"} />
        <Stat label="THROUGHPUT · RPS" value={data?.throughput_rps?.toLocaleString() || "—"} />
        <Stat label="ACTIVE AGENTS" value={data?.active_agents || "—"} accent />
        <Stat label="COMPLIANCE %" value={data?.compliance_score || "—"} />
        <Stat label="OPEN DIRECTIVES" value={data?.open_directives ?? "—"} />
        <Stat label="AUDIT CHAIN HEIGHT" value={data?.audit_chain_height?.toLocaleString() || "—"} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 border-t border-bbm-border">
        <div className="p-6 border-r border-bbm-border">
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-4">REGIONAL OPERATIONS</div>
          <table className="w-full text-left">
            <thead>
              <tr className="font-mono text-[10px] tracking-meta text-bbm-sub">
                <th className="py-2">CODE</th><th>REGION</th><th>AGENTS</th><th>STATUS</th>
              </tr>
            </thead>
            <tbody className="font-mono text-xs text-bbm-text">
              {(data?.regions || []).map((r) => (
                <tr key={r.code} className="border-t border-bbm-border/60">
                  <td className="py-2 text-bbm-brass">{r.code}</td>
                  <td>{r.label}</td>
                  <td>{r.agents}</td>
                  <td>
                    <span className={`inline-flex items-center gap-2 ${r.status === "GREEN" ? "text-bbm-accent" : "text-amber-400"}`}>
                      <span className={`w-1.5 h-1.5 rounded-full ${r.status === "GREEN" ? "bg-bbm-accent" : "bg-amber-400"}`} />
                      {r.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="p-6 bbm-scanline">
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-4">DECISION FLOW · LAST 60M</div>
          <div className="space-y-2 font-mono text-[11px]">
            <div className="flex justify-between text-bbm-text">
              <span>DECISIONS PROCESSED</span><span className="text-bbm-accent">{data?.decisions_last_60m ?? "—"}</span>
            </div>
            <div className="flex justify-between text-bbm-text">
              <span>HUMAN OVERRIDES</span><span>{data?.overrides_last_60m ?? "—"}</span>
            </div>
            <div className="flex justify-between text-bbm-text">
              <span>POLICY ADHERENCE</span><span className="text-bbm-accent">≥ 99.94%</span>
            </div>
            <div className="flex justify-between text-bbm-sub">
              <span>EAMP HANDSHAKES / S</span><span>1,287</span>
            </div>
            <div className="flex justify-between text-bbm-sub">
              <span>SEALED AUDIT BLOCKS</span><span>{data?.audit_chain_height?.toLocaleString()}</span>
            </div>
          </div>

          <div className="mt-6 border border-bbm-border bg-bbm-surface p-4">
            <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-2">ETHICAL FILTER · PASSTHROUGH</div>
            <div className="font-mono text-[11px] text-bbm-text leading-relaxed">
              All decisions passed through <span className="text-bbm-accent">EPIC.ETHICS.v4</span> with
              policy hash <span className="text-bbm-brass">SAGE-AU-2026.04.04</span>. No silent overrides
              detected in the last <span className="text-bbm-accent">14,217s</span>.
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default EpicConsole;
