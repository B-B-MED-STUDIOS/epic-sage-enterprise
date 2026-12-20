import { decisions, telecomTraces } from "@shared/schema";
import type { InsertDecision, Decision, InsertTelecomTrace, TelecomTrace } from "@shared/schema";
import { drizzle } from "drizzle-orm/better-sqlite3";
import Database from "better-sqlite3";
import { desc } from "drizzle-orm";

const sqlite = new Database("data.db");
sqlite.pragma("journal_mode = WAL");

export const db = drizzle(sqlite);

// Ensure tables exist (no migration step in this demo build)
sqlite.exec(`
  CREATE TABLE IF NOT EXISTS decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,
    description TEXT NOT NULL,
    entry_point TEXT NOT NULL,
    routed_by TEXT NOT NULL,
    executed_by TEXT NOT NULL,
    final_authority TEXT NOT NULL,
    outcome TEXT NOT NULL,
    reason TEXT NOT NULL,
    latency_ms INTEGER NOT NULL,
    created_at TEXT NOT NULL
  );
  CREATE TABLE IF NOT EXISTS telecom_traces (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    protocol TEXT NOT NULL,
    message TEXT NOT NULL,
    hops TEXT NOT NULL,
    security_score INTEGER NOT NULL,
    latency_ms INTEGER NOT NULL,
    created_at TEXT NOT NULL
  );
`);

export interface IStorage {
  createDecision(decision: InsertDecision): Promise<Decision>;
  listDecisions(): Promise<Decision[]>;
  createTelecomTrace(trace: InsertTelecomTrace): Promise<TelecomTrace>;
  listTelecomTraces(): Promise<TelecomTrace[]>;
}

export class DatabaseStorage implements IStorage {
  async createDecision(decision: InsertDecision): Promise<Decision> {
    return db.insert(decisions).values(decision).returning().get();
  }

  async listDecisions(): Promise<Decision[]> {
    return db.select().from(decisions).orderBy(desc(decisions.id)).all();
  }

  async createTelecomTrace(trace: InsertTelecomTrace): Promise<TelecomTrace> {
    return db.insert(telecomTraces).values(trace).returning().get();
  }

  async listTelecomTraces(): Promise<TelecomTrace[]> {
    return db.select().from(telecomTraces).orderBy(desc(telecomTraces.id)).all();
  }
}

export const storage = new DatabaseStorage();
