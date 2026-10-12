/**
 * Time ranges for the room-booking service.
 *
 * A range covers [start, end): it includes its start instant and excludes its
 * end instant, so a 10:00–11:00 booking and an 11:00–12:00 booking are back to
 * back, not overlapping. Times are epoch milliseconds.
 */
export interface Range {
  start: number;
  end: number;
}

export interface Booking extends Range {
  id: string;
  room: string;
}

export function makeRange(start: number, end: number): Range {
  if (!Number.isFinite(start) || !Number.isFinite(end)) {
    throw new RangeError("range bounds must be finite");
  }
  if (end < start) {
    throw new RangeError(`range ends before it starts: ${start}..${end}`);
  }
  return { start, end };
}

export function duration(r: Range): number {
  return r.end - r.start;
}

export function overlaps(a: Range, b: Range): boolean {
  return a.start <= b.end && b.start <= a.end;
}

/** The part of `a` and `b` both cover, or null when they don't overlap. */
export function intersection(a: Range, b: Range): Range | null {
  if (!overlaps(a, b)) return null;
  return { start: Math.max(a.start, b.start), end: Math.min(a.end, b.end) };
}

/** Existing bookings in the same room that `candidate` would clash with. */
export function findConflicts(candidate: Booking, existing: readonly Booking[]): Booking[] {
  return existing.filter(
    (b) => b.room === candidate.room && b.id !== candidate.id && overlaps(b, candidate),
  );
}

/** Free gaps in `room` within `window`, given its bookings. */
export function freeSlots(window: Range, bookings: readonly Booking[]): Range[] {
  const sorted = [...bookings].sort((x, y) => x.start - y.start);
  const gaps: Range[] = [];
  let cursor = window.start;
  for (const b of sorted) {
    if (b.end <= cursor) continue;
    if (b.start > cursor) gaps.push({ start: cursor, end: Math.min(b.start, window.end) });
    cursor = Math.max(cursor, b.end);
    if (cursor >= window.end) break;
  }
  if (cursor < window.end) gaps.push({ start: cursor, end: window.end });
  return gaps;
}
