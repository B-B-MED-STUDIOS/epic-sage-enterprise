import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import ASSETS from "@/lib/assets";

const Worldview = () => {
  const [data, setData] = useState(null);
  const [active, setActive] = useState(null);

  useEffect(() => {
    let mounted = true;
    const fetchData = async () => {
      try {
        const res = await api.get("/worldview/nodes");
        if (mounted) setData(res.data);
      } catch (e) {}
    };
    fetchData();
    const id = setInterval(fetchData, 5000);
    return () => { mounted = false; clearInterval(id); };
  }, []);

  const nodes = data?.nodes || [];

  return (
    <div data-testid="demo-worldview" className="border border-bbm-border bg-bbm-bg">
      <div className="flex items-center justify-between border-b border-bbm-border px-5 py-3">
        <div className="flex items-center gap-3">
          <span className="inline-block w-2 h-2 rounded-full bg-bbm-accent bbm-pulse" />
          <span className="font-mono text-[11px] tracking-meta text-bbm-text">WORLDVIEW™ · NATIONAL SITUATIONAL AWARENESS</span>
        </div>
        <div className="font-mono text-[10px] tracking-meta text-bbm-sub">
          {data ? new Date(data.generated_at).toLocaleTimeString() : "—"}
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
          <svg className="absolute inset-0 w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
            {nodes.map((n) => (
              <g key={n.id}>
                <circle
                  cx={n.x} cy={n.y} r={1.5}
                  fill={n.status === "GREEN" ? "#DFFF00" : "#FF3B30"}
                  className="cursor-pointer"
                  onClick={() => setActive(n)}
                />
                <circle
                  cx={n.x} cy={n.y} r={3.5}
                  fill="none"
                  stroke={n.status === "GREEN" ? "#DFFF00" : "#FF3B30"}
                  strokeWidth={0.25}
                  opacity={0.45}
                >
                  <animate attributeName="r" values="2;7;2" dur="3.5s" repeatCount="indefinite" />
                  <animate attributeName="opacity" values="0.6;0;0.6" dur="3.5s" repeatCount="indefinite" />
                </circle>
              </g>
            ))}
          </svg>
          <div className="absolute bottom-3 left-4 right-4 flex items-end justify-between pointer-events-none">
            <div className="font-mono text-[10px] tracking-meta text-bbm-sub">
              GRID · EPSG:7842 · LAMBERT CONFORMAL · GDA2020
            </div>
            <div className="font-mono text-[10px] tracking-meta text-bbm-brass">
              NODES {nodes.length} · SYNC OK
            </div>
          </div>
        </div>

        {/* Sidebar */}
        <div className="lg:col-span-4 bg-bbm-surface p-5">
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-4">SELECTED NODE</div>
          {active ? (
            <div className="space-y-3 font-mono text-xs text-bbm-text">
              <div className="flex justify-between"><span className="text-bbm-sub">ID</span><span>{active.id}</span></div>
              <div className="flex justify-between"><span className="text-bbm-sub">NAME</span><span>{active.label}</span></div>
              <div className="flex justify-between"><span className="text-bbm-sub">TYPE</span><span className="text-bbm-brass">{active.type}</span></div>
              <div className="flex justify-between"><span className="text-bbm-sub">STATUS</span><span className={active.status === "GREEN" ? "text-bbm-accent" : "text-amber-400"}>{active.status}</span></div>
              <div className="flex justify-between"><span className="text-bbm-sub">THROUGHPUT</span><span>{active.throughput}</span></div>
              <div className="flex justify-between"><span className="text-bbm-sub">LAST SYNC</span><span>{active.last_sync_s}s</span></div>
            </div>
          ) : (
            <div className="font-sans text-sm text-bbm-sub leading-relaxed">
              Select a node on the map to inspect its operational telemetry, classification,
              and last sovereign sync.
            </div>
          )}

          <div className="bbm-rule my-6" />
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">NODE ROSTER</div>
          <div className="space-y-1.5 max-h-72 overflow-auto pr-2">
            {nodes.map((n) => (
              <button
                key={n.id}
                data-testid={`worldview-node-${n.id}`}
                className={`w-full text-left flex items-center justify-between px-2 py-1.5 border ${
                  active?.id === n.id ? "border-bbm-accent text-bbm-accent" : "border-transparent text-bbm-text hover:border-bbm-border"
                }`}
                onClick={() => setActive(n)}
              >
                <span className="font-mono text-[11px]">
                  <span className="text-bbm-sub mr-2">{n.id}</span>{n.label}
                </span>
                <span className={`w-1.5 h-1.5 rounded-full ${n.status === "GREEN" ? "bg-bbm-accent" : "bg-red-400"}`} />
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Worldview;
