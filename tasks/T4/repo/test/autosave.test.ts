import { test } from "node:test";
import assert from "node:assert/strict";
import { AutoSaver } from "../src/autosave.ts";
import { controlledSave, tick, until } from "./helpers.ts";

test("debounces bursts into one save of the latest value", async () => {
  const s = controlledSave<string>();
  const a = new AutoSaver({ save: s.save, delayMs: 10 });
  a.schedule("h");
  a.schedule("he");
  a.schedule("hey");
  await until(() => s.calls.length === 1);
  assert.deepEqual(s.saved(), ["hey"]);
  s.calls[0].done.resolve();
  await until(() => !a.busy);
  assert.equal(a.saves, 1);
});

test("nothing is saved before the pause", async () => {
  const s = controlledSave<string>();
  const a = new AutoSaver({ save: s.save, delayMs: 30 });
  a.schedule("x");
  await tick(5);
  assert.equal(s.calls.length, 0);
  assert.equal(a.busy, true);
});

test("flush saves immediately", async () => {
  const s = controlledSave<string>();
  const a = new AutoSaver({ save: s.save, delayMs: 10_000 });
  a.schedule("draft");
  const flushed = a.flush();
  await until(() => s.calls.length === 1);
  s.calls[0].done.resolve();
  await flushed;
  assert.deepEqual(s.saved(), ["draft"]);
  assert.equal(a.busy, false);
});
