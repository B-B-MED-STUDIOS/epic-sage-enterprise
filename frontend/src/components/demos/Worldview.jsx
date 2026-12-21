import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import ASSETS from "@/lib/assets";

// WORLDVIEW, wired to the route the backend actually serves:
// /worldview/api/summary. The old /worldview/nodes endpoint does not exist,
// and the backend serves no node coordinates — so the map shows the national
// footprint only, with no plotted nodes, and the panels below show the real
// summary: graph counts, top-pressure nodes, LGA deployments, recent events.
const Worldview = () => {
  const [data, setData] = useState(null);
  const [active, setActive] = useState(null);

  useEffect(() => {
    let mounted = true;
    const fetchData = async () => {
      try {
        const res = await api.get("/worldview/api/summary");
        if (mounted) setData(res.data);
      } catch (e) {}
    };
    fetchData();
    const id = setInterval(fetchData, 5000);
    return () => { mounted = false; clearInterval(id); };
  }, []);

  const graph = data?.graph || {};
  const topPressure = graph.top_pressure || [];
  const deployments = data?.deployments || [];
  const recentEvents = data?.recent_events || [];
  const latestEvent = recentEvents[0];

  return (
    <div data-testid="demo-worldview" className="border border-bbm-border bg-bbm-bg">
      <div className="flex items-center justify-between border-b border-bbm-border px-5 py-3">
        <div className="flex items-center gap-3">
          <span className="inline-block w-2 h-2 rounded-full bg-bbm-accent bbm-pulse" />
          <span className="font-mono text-[11px] tracking-meta text-bbm-text">WORLDVIEW™ · NATIONAL SITUATIONAL AWARENESS</span>
          <span className="font-mono text-[10px] tracking-meta text-bbm-sub">MODE · {data?.mode || "—"}</span>
        </div>
        <div className="font-mono text-[10px] tracking-meta text-bbm-sub">
          {latestEvent ? new Date(latestEvent.created_at).toLocaleTimeString() : "—"}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 min-h-[520px]">
        {/* Map */}
        <div className="lg:col-span-8 relative bg-[#0E0C0A] overflow-hidden border-r border-bbm-border">
          <img
            src={ASSETS.map}
            alt="Australia topographic"
            className="absolute inset-0 w-full h-full object-cover opacity-50"
          />
          <div className="absolute inset-0 bbm-scanline pointer-events-none" />
          <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
            <div className="font-mono text-[11px] tracking-meta text-bbm-text bg-black/60 border border-bbm-border px-4 py-3 text-center max-w-md">
              Node positions are not served by the backend yet — the map shows the national footprint only.
            </div>
          </div>
          <div className="absolute bottom-3 left-4 right-4 flex items-end justify-between pointer-events-none">
            <div className="font-mono text-[10px] tracking-meta text-bbm-sub">
              GRID · EPSG:7842 · LAMBERT CONFORMAL · GDA2020
            </div>
            <div className="font-mono text-[10px] tracking-meta text-bbm-brass">
              NODES {graph.nodes ?? "—"} · EDGES {graph.edges ?? "—"} · HUBS {graph.hubs ?? "—"}
            </div>
          </div>
        </div>

        {/* Sidebar */}
        <div className="lg:col-span-4 bg-bbm-surface p-5">
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-4">TOP PRESSURE · LIVE FROM /worldview/api/summary</div>
          {active ? (
            <div className="space-y-3 font-mono text-xs text-bbm-text">
              <div className="flex justify-between"><span className="text-bbm-sub">ID</span><span>{active.id}</span></div>
              <div className="flex justify-between"><span className="text-bbm-sub">PRESSURE</span><span className="text-bbm-accent">{active.pressure}</span></div>
              <div className="font-mono text-[10px] text-bbm-sub leading-relaxed">
                Throughput and last-sync figures are not served by the backend yet.
              </div>
            </div>
          ) : (
            <div className="font-sans text-sm text-bbm-sub leading-relaxed">
              Select a node below to inspect its live pressure reading from the flow graph.
            </div>
          )}

          <div className="bbm-rule my-6" />
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">TOP PRESSURE NODES</div>
          <div className="space-y-1.5 max-h-40 overflow-auto pr-2">
            {topPressure.map((n) => (
              <button
                key={n.id}
                data-testid={`worldview-node-${n.id}`}
                className={`w-full text-left flex items-center justify-between px-2 py-1.5 border ${
                  active?.id === n.id ? "border-bbm-accent text-bbm-accent" : "border-transparent text-bbm-text hover:border-bbm-border"
                }`}
                onClick={() => setActive(n)}
              >
                <span className="font-mono text-[11px]">{n.id}</span>
                <span className="font-mono text-[11px] text-bbm-brass">pressure {n.pressure}</span>
              </button>
            ))}
            {!topPressure.length && (
              <div className="font-mono text-[11px] text-bbm-sub py-2">No pressure recorded yet.</div>
            )}
          </div>

          <div className="bbm-rule my-6" />
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">LGA DEPLOYMENTS · {deployments.length}</div>
          <div className="space-y-1.5 max-h-56 overflow-auto pr-2">
            {deployments.map((d) => (
              <div
                key={d.lga}
                data-testid={`worldview-deployment-${d.lga}`}
                className="w-full text-left flex items-center justify-between px-2 py-1.5 border border-transparent font-mono text-[11px] text-bbm-text"
              >
                <span>
                  <span className="text-bbm-sub mr-2">{d.lga}</span>{d.status}
                </span>
                <span className="text-bbm-brass">{d.spheres_deployed}/{d.spheres_planned} spheres</span>
              </div>
            ))}
            {!deployments.length && (
              <div className="font-mono text-[11px] text-bbm-sub py-2">No deployments planned yet.</div>
            )}
          </div>

          <div className="bbm-rule my-6" />
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">RECENT EVENTS</div>
          <div className="space-y-1.5 font-mono text-[11px] text-bbm-text">
            {recentEvents.slice(0, 5).map((ev) => (
              <div key={ev.node_id + ev.created_at} className="flex justify-between">
                <span>{ev.node_id} · {ev.event_type}</span>
                <span className="text-bbm-brass">{ev.value}</span>
              </div>
            ))}
            {!recentEvents.length && (
              <div className="font-mono text-[11px] text-bbm-sub py-2">No events recorded yet.</div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Worldview;
