import { test } from "node:test";
import assert from "node:assert/strict";
import { Client, HttpError } from "../src/client.ts";
import { recordingSleep, scriptedFetch } from "./fake.ts";

test("getJson returns the parsed body and sends auth", async () => {
  const f = scriptedFetch([{ status: 200, body: { ok: true } }]);
  const c = new Client({ baseUrl: "https://api.test/", token: "t0k", fetch: f.fetch });
  assert.deepEqual(await c.getJson("/items"), { ok: true });
  assert.equal(f.calls[0].url, "https://api.test/items");
  assert.equal(f.calls[0].headers?.authorization, "Bearer t0k");
});

test("postJson sends a JSON body", async () => {
  const f = scriptedFetch([{ status: 201, body: { id: 7 } }]);
  const c = new Client({ baseUrl: "https://api.test", fetch: f.fetch });
  assert.deepEqual(await c.postJson("items", { name: "x" }), { id: 7 });
  assert.equal(f.calls[0].body, '{"name":"x"}');
  assert.equal(f.calls[0].headers?.["content-type"], "application/json");
});

test("204 resolves to null", async () => {
  const c = new Client({ baseUrl: "https://api.test", fetch: scriptedFetch([204]).fetch });
  assert.equal(await c.request("DELETE", "items/1"), null);
});

test("non-2xx throws HttpError without retrying by default", async () => {
  const f = scriptedFetch([503]);
  const s = recordingSleep();
  const c = new Client({ baseUrl: "https://api.test", fetch: f.fetch, sleep: s.sleep });
  await assert.rejects(c.getJson("items"), (e: unknown) => e instanceof HttpError && e.status === 503);
  assert.equal(f.calls.length, 1);
  assert.deepEqual(s.delays, []);
});
