import type { Redis } from 'ioredis';
import pool from './db';
import { v4 as uuidv4 } from 'uuid';

const LOCK_KEY = (userId: string): string => `lock:${userId}`;
const EXCLUDE_KEY = (userId: string): string => `exclude:${userId}`;
const COOLDOWN_SECONDS = 24 * 60 * 60; // 24 hours

export async function isLocked(redis: Redis, userId: string): Promise<boolean> {
  const [lockVal, excludeVal] = await Promise.all([
    redis.get(LOCK_KEY(userId)),
    redis.get(EXCLUDE_KEY(userId)),
  ]);
  if (lockVal || excludeVal) return true;

  // Fallback to DB for persistence across Redis restarts
  const result = await pool.query(
    'SELECT locked, excluded FROM users WHERE id = $1',
    [userId],
  );
  const row = result.rows[0] as { locked: boolean; excluded: boolean } | undefined;
  return row ? row.locked || row.excluded : false;
}

export async function applyLock(
  redis: Redis,
  userId: string,
  reason: string,
  actor: 'system' | 'admin' | 'user',
  ttlSeconds?: number,
): Promise<void> {
  if (ttlSeconds) {
    await redis.setex(LOCK_KEY(userId), ttlSeconds, '1');
  } else {
    await redis.set(LOCK_KEY(userId), '1');
  }
  await pool.query('UPDATE users SET locked = true WHERE id = $1', [userId]);
  await pool.query(
    `INSERT INTO lock_audit (id, user_id, action, reason, actor) VALUES ($1, $2, $3, $4, $5)`,
    [uuidv4(), userId, 'LOCK', reason, actor],
  );
}

export async function releaseLock(
  redis: Redis,
  userId: string,
  actor: 'admin',
): Promise<void> {
  await redis.del(LOCK_KEY(userId));
  await pool.query('UPDATE users SET locked = false WHERE id = $1', [userId]);
  await pool.query(
    `INSERT INTO lock_audit (id, user_id, action, reason, actor) VALUES ($1, $2, $3, $4, $5)`,
    [uuidv4(), userId, 'UNLOCK', 'Manual admin unlock', actor],
  );
}

export async function selfExclude(
  redis: Redis,
  userId: string,
  durationDays: number,
): Promise<void> {
  const ttl = durationDays * 24 * 60 * 60;
  await redis.setex(EXCLUDE_KEY(userId), ttl, '1');
  await redis.del(LOCK_KEY(userId)); // clear any transient lock
  await pool.query('UPDATE users SET excluded = true, locked = false WHERE id = $1', [userId]);
  await pool.query(
    `INSERT INTO lock_audit (id, user_id, action, reason, actor) VALUES ($1, $2, $3, $4, $5)`,
    [
      uuidv4(),
      userId,
      'SELF_EXCLUDE',
      `Self-exclusion for ${durationDays} days`,
      'user',
    ],
  );
}

export async function enforceCooldown(
  redis: Redis,
  userId: string,
): Promise<boolean> {
  const key = `unlock_cooldown:${userId}`;
  const val = await redis.get(key);
  if (val) return true; // still in cooldown
  await redis.setex(key, COOLDOWN_SECONDS, '1');
  return false;
}
