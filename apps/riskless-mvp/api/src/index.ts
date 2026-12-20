import 'dotenv/config';
import express, { type Request, type Response, type NextFunction } from 'express';
import cors from 'cors';
import { createServer } from 'http';
import { WebSocketServer, WebSocket } from 'ws';
import Redis from 'ioredis';
import jwt from 'jsonwebtoken';
import bcrypt from 'bcryptjs';
import { v4 as uuidv4 } from 'uuid';
import { initDb } from './db';
import pool from './db';
import { isLocked, applyLock, releaseLock, selfExclude } from './locks';
import { publishEvent } from './analyticsPublisher';

const PORT = parseInt(process.env['PORT'] ?? '4000', 10);
const JWT_SECRET = process.env['JWT_SECRET'] ?? 'change_me';

const app = express();
app.use(cors());
app.use(express.json());

const redis = new Redis(process.env['REDIS_URL'] ?? 'redis://localhost:6379');

// ── WebSocket coach channel ───────────────────────────────────────────────────────────
const server = createServer(app);
const wss = new WebSocketServer({ server, path: '/ws' });
const userSockets = new Map<string, WebSocket>();

function sendCoachMessage(
  userId: string,
  message: string,
  severity: 'info' | 'warning' | 'critical',
): void {
  const ws = userSockets.get(userId);
  if (ws?.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify({ type: 'COACH_MESSAGE', message, severity, ts: Date.now() }));
  }
}

wss.on('connection', (ws, req) => {
  const url = new URL(req.url ?? '', `http://localhost`);
  const token = url.searchParams.get('token');
  if (!token) { ws.close(4001, 'Unauthorised'); return; }

  try {
    const payload = jwt.verify(token, JWT_SECRET) as { sub: string };
    userSockets.set(payload.sub, ws);
    ws.on('close', () => userSockets.delete(payload.sub));
    ws.send(JSON.stringify({ type: 'CONNECTED', userId: payload.sub }));
  } catch {
    ws.close(4001, 'Invalid token');
  }
});

// ── Auth middleware ────────────────────────────────────────────────────────────────────
function requireAuth(req: Request, res: Response, next: NextFunction): void {
  const auth = req.headers.authorization;
  if (!auth?.startsWith('Bearer ')) { res.status(401).json({ error: 'Unauthorised' }); return; }
  try {
    const payload = jwt.verify(auth.slice(7), JWT_SECRET) as { sub: string };
    (req as Request & { userId: string }).userId = payload.sub;
    next();
  } catch {
    res.status(401).json({ error: 'Invalid token' });
  }
}

// Express 4 expects void-returning handlers; an async handler returns a Promise,
// which @typescript-eslint/no-misused-promises flags. Wrap async handlers so a
// rejected promise is forwarded to Express (500 via its default error handler)
// instead of surfacing as an unhandled rejection.
function asyncHandler(
  fn: (req: Request, res: Response, next: NextFunction) => Promise<void>,
): (req: Request, res: Response, next: NextFunction) => void {
  return (req, res, next): void => {
    void fn(req, res, next).catch(next);
  };
}

// ── Routes ────────────────────────────────────────────────────────────────────────────

// Health check
app.get('/health', (_req, res) => res.json({ status: 'ok', ts: new Date().toISOString() }));

// Login
app.post('/auth/login', asyncHandler(async (req: Request, res: Response) => {
  const { email, password } = req.body as { email?: string; password?: string };
  if (!email || !password) { res.status(400).json({ error: 'email and password required' }); return; }

  const result = await pool.query('SELECT * FROM users WHERE email = $1', [email]);
  const user = result.rows[0] as { id: string; password: string; locked: boolean; excluded: boolean } | undefined;
  if (!user || !(await bcrypt.compare(password, user.password))) {
    res.status(401).json({ error: 'Invalid credentials' }); return;
  }
  if (user.locked || user.excluded) { res.status(403).json({ error: 'Account locked or excluded' }); return; }

  const token = jwt.sign({ sub: user.id }, JWT_SECRET, { expiresIn: '8h' });
  res.json({ token, userId: user.id });
}));

// Create session
app.post('/sessions', requireAuth, asyncHandler(async (req: Request, res: Response) => {
  const userId = (req as Request & { userId: string }).userId;
  if (await isLocked(redis, userId)) {
    res.status(403).json({ error: 'Account locked' }); return;
  }
  const id = uuidv4();
  await pool.query('INSERT INTO sessions (id, user_id) VALUES ($1, $2)', [id, userId]);
  res.status(201).json({ sessionId: id });
}));

// Ingest event
app.post('/sessions/:id/events', requireAuth, asyncHandler(async (req: Request, res: Response) => {
  const userId = (req as Request & { userId: string }).userId;
  if (await isLocked(redis, userId)) {
    sendCoachMessage(userId, 'Your account is currently locked. Please take a break.', 'critical');
    res.status(403).json({ error: 'Account locked' }); return;
  }

  const { eventType, amountCents, outcome, metadata } = req.body as {
    eventType: string;
    amountCents?: number;
    outcome?: string;
    metadata?: Record<string, unknown>;
  };

  if (!eventType) { res.status(400).json({ error: 'eventType required' }); return; }

  const id = uuidv4();
  await pool.query(
    `INSERT INTO events (id, session_id, user_id, event_type, amount_cents, outcome)
     VALUES ($1, $2, $3, $4, $5, $6)`,
    [id, req.params['id'], userId, eventType, amountCents ?? null, outcome ?? null],
  );

  await publishEvent(redis, {
    userId, sessionId: req.params['id'] ?? '', eventType,
    amountCents, outcome, metadata,
  });

  // Emergent lock: bet >$500 in single event
  if (amountCents && amountCents > 50000) {
    await applyLock(redis, userId, 'Single bet exceeded $500 threshold', 'system', 3600);
    sendCoachMessage(
      userId,
      'Whoa mate — that\'s a big one. We\'ve put a temporary pause on your session. Take a breather.',
      'critical',
    );
  } else if (amountCents && amountCents > 20000) {
    sendCoachMessage(
      userId,
      'Hey, just checking in. That bet is getting sizeable. Everything okay?',
      'warning',
    );
  }

  res.status(201).json({ eventId: id });
}));

// Get insights
app.get('/sessions/:id/insights', requireAuth, asyncHandler(async (req: Request, res: Response) => {
  const result = await pool.query(
    'SELECT * FROM insights WHERE session_id = $1 ORDER BY created_at DESC LIMIT 50',
    [req.params['id']],
  );
  res.json({ insights: result.rows });
}));

// Manual lock
app.post('/users/:id/lock', requireAuth, asyncHandler(async (req: Request, res: Response) => {
  const { reason } = req.body as { reason?: string };
  await applyLock(redis, req.params['id'] ?? '', reason ?? 'Manual lock', 'admin');
  res.json({ locked: true });
}));

// Unlock
app.delete('/users/:id/lock', requireAuth, asyncHandler(async (req: Request, res: Response) => {
  await releaseLock(redis, req.params['id'] ?? '', 'admin');
  res.json({ locked: false });
}));

// Self-exclusion
app.post('/users/:id/self-exclude', requireAuth, asyncHandler(async (req: Request, res: Response) => {
  const { durationDays } = req.body as { durationDays?: number };
  await selfExclude(redis, req.params['id'] ?? '', durationDays ?? 30);
  sendCoachMessage(
    req.params['id'] ?? '',
    'Your self-exclusion is active. We\'re here when you\'re ready. Support: 1800 858 858.',
    'critical',
  );
  res.json({ excluded: true, durationDays: durationDays ?? 30 });
}));

// Data export (GDPR/privacy)
app.get('/users/:id/export', requireAuth, asyncHandler(async (req: Request, res: Response) => {
  const userId = req.params['id'];
  const [events, insights] = await Promise.all([
    pool.query('SELECT * FROM events WHERE user_id = $1 ORDER BY created_at', [userId]),
    pool.query('SELECT * FROM insights WHERE user_id = $1 ORDER BY created_at', [userId]),
  ]);
  res.json({ userId, events: events.rows, insights: insights.rows });
}));

// Data delete (right to erasure)
app.delete('/users/:id/data', requireAuth, asyncHandler(async (req: Request, res: Response) => {
  await pool.query('DELETE FROM users WHERE id = $1', [req.params['id']]);
  res.json({ deleted: true });
}));

// ── Bootstrap ────────────────────────────────────────────────────────────────────────
const start = async (): Promise<void> => {
  await initDb();
  server.listen(PORT, () => {
    console.info(`[api] Listening on http://localhost:${PORT}`);
    console.info(`[ws]  Coach channel on ws://localhost:${PORT}/ws`);
  });
};

void start();

export { app, server };
