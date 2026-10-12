import { test } from "node:test";
import assert from "node:assert/strict";
import { duration, findConflicts, freeSlots, makeRange, overlaps, type Booking } from "../src/ranges.ts";

const H = 3_600_000;
const at = (hour: number) => Date.UTC(2026, 8, 1, 0) + hour * H;
const booking = (id: string, room: string, from: number, to: number): Booking => ({
  id, room, start: at(from), end: at(to),
});

test("makeRange rejects reversed bounds", () => {
  assert.throws(() => makeRange(at(11), at(10)), RangeError);
  assert.equal(duration(makeRange(at(9), at(11))), 2 * H);
});

test("partially overlapping ranges overlap", () => {
  assert.equal(overlaps(makeRange(at(9), at(11)), makeRange(at(10), at(12))), true);
});

test("disjoint ranges do not overlap", () => {
  assert.equal(overlaps(makeRange(at(9), at(10)), makeRange(at(12), at(13))), false);
});

test("conflicts only count the same room", () => {
  const existing = [booking("a", "red", 9, 11), booking("b", "blue", 9, 11)];
  const ids = findConflicts(booking("new", "red", 10, 12), existing).map((b) => b.id);
  assert.deepEqual(ids, ["a"]);
});

test("free slots between bookings", () => {
  const slots = freeSlots(makeRange(at(8), at(18)), [booking("a", "red", 9, 10), booking("b", "red", 12, 13)]);
  assert.deepEqual(slots, [
    { start: at(8), end: at(9) },
    { start: at(10), end: at(12) },
    { start: at(13), end: at(18) },
  ]);
});
