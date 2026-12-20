import type { Express } from "express";
import { createServer } from 'node:http';
import type { Server } from 'node:http';
import { storage } from "./storage";
import { decisionRequestSchema, telecomRequestSchema, type TraceHop } from "@shared/schema";

// --- Governance Command Chain routing table (from BBMEDS full-stack architecture) ---
const COMMAND_CHAIN: Record<
  string,
  { entryPoint: string; routedBy: string; executedBy: string; finalAuthority: string }
> = {
  operational: { entryPoint: "S.A.G.E", routedBy: "SCROSS", executedBy: "S.A.G.E", finalAuthority: "EPIC.OS rules" },
  compliance: { entryPoint: "CivicLens", routedBy: "SCROSS", executedBy: "EPIC.OS", finalAuthority: "EPIC.OS" },
  government: { entryPoint: "Any plane", routedBy: "SCROSS", executedBy: "EPIC.OS", finalAuthority: "BOB (IAI)" },
  field: { entryPoint: "Walk-To-Map", routedBy: "SCROSS", executedBy: "S.A.G.E", finalAuthority: "EPIC.OS rules" },
  device: { entryPoint: "UNI device", routedBy: "OZ7 / UNI-SCROSS", executedBy: "BOB / S.A.G.E", finalAuthority: "BOB (IAI)" },
};

const RISK_TERMS = [
  "override", "bypass", "disable", "delete all", "unauthorized", "no audit",
  "ignore compliance", "skip approval", "without consent", "backdoor",
];

function evaluateDecision(eventType: string, description: string) {
  const lower = description.toLowerCase();
  const flagged = RISK_TERMS.some((term) => lower.includes(term));
  const outcome = flagged ? "blocked" : "approved";
  const reason = flagged
    ? "EPIC.OS ruleset flagged a governance/compliance conflict in the requested action — routed to manual review."
    : eventType === "government"
      ? "Cleared EPIC.OS ruleset and jurisdiction checks. BOB (IAI) issued final green-light authority."
      : "Cleared EPIC.OS ruleset — no jurisdiction or compliance conflict detected.";
  return { outcome, reason };
}

function simulatedLatency(eventType: string) {
  const base = eventType === "government" || eventType === "device" ? 120 : 70;
  return base + Math.floor(Math.random() * 90);
}

// --- OZ7 (sovereign) vs SS7 (legacy) telecom trace simulation ---
function buildTrace(protocol: "OZ7" | "SS7"): { hops: TraceHop[]; securityScore: number; latencyMs: number } {
  if (protocol === "OZ7") {
    const hops: TraceHop[] = [
      { label: "UNI device handset", detail: "Message originates on sovereign UNI hardware", secure: true },
      { label: "OZ7 protocol layer", detail: "Local encrypted handshake — no foreign carrier dependency", secure: true },
      { label: "UNI-SCROSS routing", detail: "Jurisdiction-aware dispatch, stays within sovereign network boundary", secure: true },
      { label: "UNI-SHIELD", detail: "Zero-trust cryptographic enforcement checkpoint", secure: true },
      { label: "BOB (IAI) authority", detail: "Final companion-intelligence confirmation before delivery", secure: true },
    ];
    return {
      hops,
      securityScore: 92 + Math.floor(Math.random() * 7),
      latencyMs: 55 + Math.floor(Math.random() * 60),
    };
  }
  const hops: TraceHop[] = [
    { label: "Handset (carrier network)", detail: "Message enters standard mobile carrier network", secure: true },
    { label: "Global SS7 interconnect", detail: "Routed through international signaling exchange — no end-to-end encryption by design", secure: false },
    { label: "Foreign carrier hop", detail: "Passes through third-party carrier infrastructure outside sovereign control", secure: false },
    { label: "SS7 signaling exploit surface", detail: "Known interception/location-tracking vulnerability class, documented industry-wide since 2014", secure: false },
    { label: "Delivery", detail: "Message delivered — no sovereign audit trail retained", secure: false },
  ];
  return {
    hops,
    securityScore: 22 + Math.floor(Math.random() * 18),
    latencyMs: 160 + Math.floor(Math.random() * 220),
  };
}

export async function registerRoutes(
  httpServer: Server,
  app: Express
): Promise<Server> {
  app.post("/api/decisions", async (req, res) => {
    const parsed = decisionRequestSchema.safeParse(req.body);
    if (!parsed.success) {
      return res.status(400).json({ error: parsed.error.message });
    }
    const { eventType, description } = parsed.data;
    const chain = COMMAND_CHAIN[eventType];
    const { outcome, reason } = evaluateDecision(eventType, description);
    const decision = await storage.createDecision({
      eventType,
      description,
      entryPoint: chain.entryPoint,
      routedBy: chain.routedBy,
      executedBy: chain.executedBy,
      finalAuthority: chain.finalAuthority,
      outcome,
      reason,
      latencyMs: simulatedLatency(eventType),
      createdAt: new Date().toISOString(),
    });
    res.json(decision);
  });

  app.get("/api/decisions", async (_req, res) => {
    res.json(await storage.listDecisions());
  });

  app.post("/api/telecom-traces", async (req, res) => {
    const parsed = telecomRequestSchema.safeParse(req.body);
    if (!parsed.success) {
      return res.status(400).json({ error: parsed.error.message });
    }
    const { protocol, message } = parsed.data;
    const { hops, securityScore, latencyMs } = buildTrace(protocol);
    const trace = await storage.createTelecomTrace({
      protocol,
      message,
      hops: JSON.stringify(hops),
      securityScore,
      latencyMs,
      createdAt: new Date().toISOString(),
    });
    res.json({ ...trace, hops });
  });

  app.get("/api/telecom-traces", async (_req, res) => {
    const traces = await storage.listTelecomTraces();
    res.json(traces.map((t) => ({ ...t, hops: JSON.parse(t.hops) })));
  });

  app.get("/api/audit/export.csv", async (_req, res) => {
    const decisions = await storage.listDecisions();
    const header = ["audit_ref", "timestamp", "event_type", "description", "entry_point", "routed_by", "executed_by", "final_authority", "outcome", "reason", "latency_ms"];
    const escape = (v: string) => `"${v.replace(/"/g, '""')}"`;
    const rows = decisions.map((d) => [
      `AUD-${String(d.id).padStart(6, "0")}`,
      d.createdAt,
      d.eventType,
      d.description,
      d.entryPoint,
      d.routedBy,
      d.executedBy,
      d.finalAuthority,
      d.outcome,
      d.reason,
      String(d.latencyMs),
    ].map(escape).join(","));
    const csv = [header.join(","), ...rows].join("\n");
    res.setHeader("Content-Type", "text/csv");
    res.setHeader("Content-Disposition", "attachment; filename=bbmeds-audit-trail.csv");
    res.send(csv);
  });

  return httpServer;
}
