import { sqliteTable, text, integer } from "drizzle-orm/sqlite-core";
import { createInsertSchema } from "drizzle-zod";
import { z } from "zod";

// Governance decisions routed through the ecostack (EPIC.OS / SCROSS / S.A.G.E / BOB)
export const decisions = sqliteTable("decisions", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  eventType: text("event_type").notNull(), // operational | compliance | government | field | device
  description: text("description").notNull(),
  entryPoint: text("entry_point").notNull(),
  routedBy: text("routed_by").notNull(),
  executedBy: text("executed_by").notNull(),
  finalAuthority: text("final_authority").notNull(),
  outcome: text("outcome").notNull(), // approved | blocked
  reason: text("reason").notNull(),
  latencyMs: integer("latency_ms").notNull(),
  createdAt: text("created_at").notNull(),
});

export const insertDecisionSchema = createInsertSchema(decisions).omit({ id: true });
export type InsertDecision = z.infer<typeof insertDecisionSchema>;
export type Decision = typeof decisions.$inferSelect;

// Request body a client actually submits for a decision simulation
export const decisionRequestSchema = z.object({
  eventType: z.enum(["operational", "compliance", "government", "field", "device"]),
  description: z.string().min(1).max(200),
});
export type DecisionRequest = z.infer<typeof decisionRequestSchema>;

// Telecom traces comparing OZ7 (sovereign) vs legacy SS7 routing
export const telecomTraces = sqliteTable("telecom_traces", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  protocol: text("protocol").notNull(), // OZ7 | SS7
  message: text("message").notNull(),
  hops: text("hops").notNull(), // JSON string: {label, detail, secure}[]
  securityScore: integer("security_score").notNull(),
  latencyMs: integer("latency_ms").notNull(),
  createdAt: text("created_at").notNull(),
});

export const insertTelecomTraceSchema = createInsertSchema(telecomTraces).omit({ id: true });
export type InsertTelecomTrace = z.infer<typeof insertTelecomTraceSchema>;
export type TelecomTrace = typeof telecomTraces.$inferSelect;

export const telecomRequestSchema = z.object({
  protocol: z.enum(["OZ7", "SS7"]),
  message: z.string().min(1).max(200),
});
export type TelecomRequest = z.infer<typeof telecomRequestSchema>;

export type TraceHop = { label: string; detail: string; secure: boolean };
