import { test } from "node:test";
import assert from "node:assert/strict";
import { buildReport, parseOrderRow, safeParse, totalsByTier, type Customer } from "../src/report.ts";
import { PriceCache, formatters, withDiscount } from "../src/cache.ts";

const customers: Customer[] = [
  { id: "c1", name: "Acme", tier: "gold" },
  { id: "c2", name: "Bolt Co", tier: "standard" },
];

test("parses and reports orders", () => {
  const orders = [
    parseOrderRow("o1,c1,2026-08-02,2026-08-04,A:2:150,B:1:999"),
    parseOrderRow("o2,c2,2026-08-03,,A:10:150"),
    parseOrderRow("o3,c9,2026-08-05,,C:1:100"),
  ];
  assert.deepEqual(buildReport(orders, customers), [
    { orderId: "o1", customer: "Acme", totalCents: 1299, shipped: "2026-08-04" },
    { orderId: "o2", customer: "Bolt Co", totalCents: 1500, shipped: "not shipped" },
    { orderId: "o3", customer: "unknown (c9)", totalCents: 100, shipped: "not shipped" },
  ]);
});

test("totals by tier", () => {
  const orders = [
    parseOrderRow("o1,c1,2026-08-02,,A:2:150"),
    parseOrderRow("o2,c2,2026-08-03,,A:10:150"),
    parseOrderRow("o3,c1,2026-08-05,,C:1:100"),
  ];
  assert.deepEqual(totalsByTier(orders, customers), { gold: 400, standard: 1500 });
});

test("safeParse collects errors", () => {
  const { orders, errors } = safeParse(["o1,c1,2026-08-02,,A:1:1", "o2,c1,not-a-date,,A:1:1"]);
  assert.equal(orders.length, 1);
  assert.deepEqual(errors, ["bad date in o2"]);
});

test("price cache loads lazily and refreshes when stale", async () => {
  let loads = 0;
  let now = 0;
  const cache = new PriceCache(async () => ({ A: 100 + loads++ }), 1000, () => now);
  assert.equal(await cache.price("A"), 100);
  now = 500;
  assert.equal(await cache.price("A"), 100);
  now = 1501;
  assert.equal(await cache.price("A"), 101);
  assert.equal(await cache.priceOr("Z", 7), 7);
  await assert.rejects(cache.price("Z"), /no price for Z/);
});

test("formatting helpers", () => {
  assert.equal(withDiscount(1000, 15), 850);
  assert.equal(formatters.format(1234), "USD 12.34");
});
