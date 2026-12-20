import { Pool } from 'pg';
import * as fs from 'fs';
import * as path from 'path';

const pool = new Pool({
  connectionString: process.env['DATABASE_URL'],
});

export async function initDb(): Promise<void> {
  const schema = fs.readFileSync(path.join(__dirname, 'schema.sql'), 'utf-8');
  await pool.query(schema);
  await seedTestData();
}

async function seedTestData(): Promise<void> {
  // Idempotent seed: test-user-1
  const existing = await pool.query('SELECT id FROM users WHERE id = $1', ['test-user-1']);
  if (existing.rowCount && existing.rowCount > 0) return;

  await pool.query(
    `INSERT INTO users (id, email, password) VALUES ($1, $2, $3)`,
    [
      'test-user-1',
      'test@riskless.dev',
      // bcrypt hash of 'testpassword123', rounds=10
      '$2b$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi',
    ],
  );

  const sessionId = 'seed-session-1';
  await pool.query(
    `INSERT INTO sessions (id, user_id) VALUES ($1, $2)`,
    [sessionId, 'test-user-1'],
  );

  // Sample escalation events
  const events = [
    { id: 'ev-1', type: 'BET_PLACED', amount: 5000, outcome: null },
    { id: 'ev-2', type: 'BET_RESULT', amount: 5000, outcome: 'LOSS' },
    { id: 'ev-3', type: 'BET_PLACED', amount: 15000, outcome: null },
    { id: 'ev-4', type: 'BET_RESULT', amount: 15000, outcome: 'LOSS' },
    { id: 'ev-5', type: 'BET_PLACED', amount: 50000, outcome: null },
    { id: 'ev-6', type: 'BET_RESULT', amount: 50000, outcome: 'LOSS' },
  ];

  for (const e of events) {
    await pool.query(
      `INSERT INTO events (id, session_id, user_id, event_type, amount_cents, outcome)
       VALUES ($1, $2, $3, $4, $5, $6)`,
      [e.id, sessionId, 'test-user-1', e.type, e.amount, e.outcome],
    );
  }

  console.info('[db] Test data seeded: test-user-1 + seed-session-1 with 6 escalation events');
}

export default pool;
