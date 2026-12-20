import { useEffect, useState } from "react";
import { api } from "@/lib/api";

const AuditLog = () => {
  const [rows, setRows] = useState([]);
  const [verified, setVerified] = useState(true);
  const [filter, setFilter] = useState("");

  useEffect(() => {
    const fetchData = async () => {
      try {
        const res = await api.get("/sage/audit", { params: { limit: 40 } });
        setRows(res.data?.ledger || []);
        setVerified(!!res.data?.verified);
      } catch (e) {}
    };
    fetchData();
    const id = setInterval(fetchData, 8000);
    return () => clearInterval(id);
  }, []);

  const filtered = rows.filter((r) =>
    !filter ||
    r.action.toLowerCase().includes(filter.toLowerCase()) ||
    r.agent.toLowerCase().includes(filter.toLowerCase()) ||
    r.region.toLowerCase().includes(filter.toLowerCase())
  );

  return (
    <div data-testid="demo-audit-log" className="border border-bbm-border bg-bbm-bg">
      <div className="flex items-center justify-between border-b border-bbm-border px-5 py-3">
        <div className="flex items-center gap-3">
          <span className="inline-block w-2 h-2 rounded-full bg-bbm-accent bbm-pulse" />
          <span className="font-mono text-[11px] tracking-meta text-bbm-text">S.A.G.E™ · GOVERNANCE LEDGER</span>
          <span className={`font-mono text-[10px] tracking-meta ${verified ? "text-bbm-accent" : "text-red-400"}`}>
            {verified ? "CHAIN VERIFIED" : "CHAIN BROKEN"}
          </span>
        </div>
        <input
          data-testid="audit-filter"
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          placeholder="filter · action / agent / region"
          className="bg-transparent border-b border-bbm-border focus:border-bbm-accent outline-none font-mono text-[11px] text-bbm-text py-1 px-2 w-72 placeholder:text-bbm-sub"
        />
      </div>

      <div className="overflow-auto">
        <table className="w-full text-left font-mono text-[11px]">
          <thead>
            <tr className="bg-bbm-oxblood/60 text-bbm-text">
              <th className="py-2 px-4 tracking-meta text-[10px]">HEIGHT</th>
              <th className="py-2 px-4 tracking-meta text-[10px]">TIMESTAMP · UTC</th>
              <th className="py-2 px-4 tracking-meta text-[10px]">ACTION</th>
              <th className="py-2 px-4 tracking-meta text-[10px]">AGENT</th>
              <th className="py-2 px-4 tracking-meta text-[10px]">REGION</th>
              <th className="py-2 px-4 tracking-meta text-[10px]">SHA256 · TRUNC</th>
              <th className="py-2 px-4 tracking-meta text-[10px]">PREV</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((r, i) => (
              <tr key={r.height} className={`border-t border-bbm-border ${i % 2 ? "bg-bbm-surface/40" : ""}`}>
                <td className="py-2 px-4 text-bbm-brass">{r.height}</td>
                <td className="py-2 px-4 text-bbm-text">{new Date(r.ts).toISOString().replace("T", " ").slice(0, 19)}Z</td>
                <td className="py-2 px-4 text-bbm-accent">{r.action}</td>
                <td className="py-2 px-4 text-bbm-text">{r.agent}</td>
                <td className="py-2 px-4 text-bbm-sub">{r.region}</td>
                <td className="py-2 px-4 text-bbm-text truncate max-w-[180px]">{r.hash}</td>
                <td className="py-2 px-4 text-bbm-sub truncate max-w-[140px]">{r.prev_hash}</td>
              </tr>
            ))}
            {!filtered.length && (
              <tr><td colSpan={7} className="py-8 px-4 text-center text-bbm-sub">No ledger entries match filter.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default AuditLog;
