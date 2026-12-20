import type { Redis } from 'ioredis';

const STREAM_KEY = process.env['ANALYTICS_STREAM_KEY'] ?? 'riskless:events';
const MAX_STREAM_LENGTH = 100_000;

export interface BetEvent {
  userId: string;
  sessionId: string;
  eventType: string;
  // Explicit `| undefined` on optional props: tsconfig sets
  // `exactOptionalPropertyTypes: true`, so callers passing a possibly-undefined
  // value (e.g. index.ts passing `amountCents` straight from the request body)
  // must be assignable. Without this, `tsc` fails with TS2379.
  amountCents?: number | undefined;
  outcome?: string | undefined;
  metadata?: Record<string, unknown> | undefined;
}

export async function publishEvent(
  redis: Redis,
  event: BetEvent,
): Promise<void> {
  await redis.xadd(
    STREAM_KEY,
    'MAXLEN',
    '~',
    String(MAX_STREAM_LENGTH),
    '*',
    'userId', event.userId,
    'sessionId', event.sessionId,
    'eventType', event.eventType,
    'amountCents', String(event.amountCents ?? 0),
    'outcome', event.outcome ?? '',
    'metadata', JSON.stringify(event.metadata ?? {}),
    'ts', String(Date.now()),
  );
}
