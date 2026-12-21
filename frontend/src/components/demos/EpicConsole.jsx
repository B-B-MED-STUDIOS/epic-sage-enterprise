import { useEffect, useState } from "react";
import { api } from "@/lib/api";

const Stat = ({ label, value, accent }) => (
  <div className="border border-bbm-border p-5 bg-bbm-surface">
    <div className="font-mono text-[10px] tracking-meta text-bbm-sub mb-2">{label}</div>
    <div className={`font-mono text-2xl ${accent ? "text-bbm-accent" : "text-bbm-text"}`}>{value}</div>
  </div>
);

// EPIC console, wired to the routes the backend actually serves:
//   /epic/status, /epic/events, /epic/allocations, /worldview/api/summary,
//   /epicos/status.
// The old /epic/metrics endpoint does not exist, and neither do per-region
// telemetry, latency or throughput figures — this console shows only what the
// backend actually returns, and says so where a figure is not served yet.
const EpicConsole = () => {
  const [status, setStatus] = useState(null);
  const [events, setEvents] = useState([]);
  const [allocations, setAllocations] = useState([]);
  const [summary, setSummary] = useState(null);
  const [epicos, setEpicos] = useState(null);
  const [tick, setTick] = useState(0);

  useEffect(() => {
    let mounted = true;
    const fetchData = async () => {
      const [s, e, a, w, o] = await Promise.allSettled([
        api.get("/epic/status"),
        api.get("/epic/events", { params: { limit: 50 } }),
        api.get("/epic/allocations", { params: { limit: 50 } }),
        api.get("/worldview/api/summary"),
        api.get("/epicos/status"),
      ]);
      if (!mounted) return;
      if (s.status === "fulfilled") setStatus(s.value.data);
      if (e.status === "fulfilled") setEvents(e.value.data?.events || []);
      if (a.status === "fulfilled") setAllocations(a.value.data?.allocations || []);
      if (w.status === "fulfilled") setSummary(w.value.data);
      if (o.status === "fulfilled") setEpicos(o.value.data);
    };
    fetchData();
    const id = setInterval(() => { setTick((t) => t + 1); fetchData(); }, 4000);
    return () => { mounted = false; clearInterval(id); };
  }, []);

  const counts = summary?.counts || {};
  const latestEvent = events[0];
  const loaded = status || summary || epicos;

  return (
    <div data-testid="demo-epic-console" className="border border-bbm-border bg-bbm-bg">
      <div className="flex items-center justify-between border-b border-bbm-border px-5 py-3">
        <div className="flex items-center gap-3">
          <span className="inline-block w-2 h-2 rounded-full bg-bbm-accent bbm-pulse" />
          <span className="font-mono text-[11px] tracking-meta text-bbm-text">EPIC™ CONSOLE · SIMULATED</span>
          <span className="font-mono text-[10px] tracking-meta text-bbm-sub">tick {tick}</span>
        </div>
        <div className="font-mono text-[10px] tracking-meta text-bbm-sub">
          {latestEvent ? new Date(latestEvent.created_at).toLocaleTimeString() : "—"}
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-px bg-bbm-border">
        <Stat label="SERVICE" value={status?.service || "—"} accent />
        <Stat label="STATUS" value={status?.status || "—"} />
        <Stat label="MODE" value={epicos?.mode || "—"} />
        <Stat label="CERTIFICATION" value={status?.certification || "—"} />
        <Stat label="EVENTS RECORDED" value={counts.events ?? "—"} accent />
        <Stat label="ALLOCATIONS" value={counts.allocations ?? "—"} />
        <Stat label="DECISIONS SEALED" value={counts.decisions ?? "—"} />
        <Stat label="AUDIT ENTRIES" value={counts.audit_entries ?? "—"} />
        <Stat label="LGAS PLANNED" value={counts.lgas_planned ?? "—"} />
        <Stat label="LGAS DEPLOYED" value={counts.lgas_deployed ?? "—"} />
        <Stat label="AUDIT CHAIN" value={epicos ? (epicos.chain_valid ? "VERIFIED" : "BROKEN") : "—"} accent />
        <Stat label="DATA RESIDENCY" value={epicos?.data_residency || "—"} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 border-t border-bbm-border">
        <div className="p-6 border-r border-bbm-border">
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-4">RECENT EVENTS · LIVE FROM /epic/events</div>
          {events.length ? (
            <table className="w-full text-left">
              <thead>
                <tr className="font-mono text-[10px] tracking-meta text-bbm-sub">
                  <th className="py-2">NODE</th><th>TYPE</th><th>VALUE</th><th>PRESSURE</th>
                </tr>
              </thead>
              <tbody className="font-mono text-xs text-bbm-text">
                {events.slice(0, 10).map((ev) => (
                  <tr key={ev.id} className="border-t border-bbm-border/60">
                    <td className="py-2 text-bbm-brass">{ev.node_id}</td>
                    <td>{ev.event_type}</td>
                    <td>{ev.value}</td>
                    <td>{ev.pressure_after}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <div className="font-mono text-xs text-bbm-sub py-4">No events recorded yet.</div>
          )}
        </div>
        <div className="p-6 bbm-scanline">
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-4">RECENT ALLOCATIONS · LIVE FROM /epic/allocations</div>
          {allocations.length ? (
            <div className="space-y-2 font-mono text-[11px]">
              {allocations.slice(0, 8).map((al) => (
                <div key={al.id} className="flex justify-between text-bbm-text">
                  <span>{al.from_node} → {al.to_node} · {al.resource_type}</span>
                  <span className="text-bbm-accent">qty {al.quantity} · P{al.priority}</span>
                </div>
              ))}
            </div>
          ) : (
            <div className="font-mono text-xs text-bbm-sub py-4">No allocations recorded yet.</div>
          )}

          <div className="mt-6 border border-bbm-border bg-bbm-surface p-4">
            <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-2">AUDIT CHAIN · LIVE FROM /epicos/status</div>
            <div className="font-mono text-[11px] text-bbm-text leading-relaxed">
              {epicos ? (
                <>Chain {epicos.chain_valid ? "verified" : "broken"} · {epicos.audit_entries} audit entries · {epicos.decisions} decisions sealed. Data residency {epicos.data_residency}.</>
              ) : (
                "Chain state not loaded yet."
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="border-t border-bbm-border px-5 py-3 font-mono text-[10px] tracking-meta text-bbm-sub">
        {!loaded
          ? "Waiting for the backend…"
          : "Latency, throughput and per-region telemetry are not served by the backend yet — this console shows only what the backend actually returns."}
      </div>
    </div>
  );
};

export default EpicConsole;
