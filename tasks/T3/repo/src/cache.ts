// Memoising lookup table for SKU prices, refreshed on demand.

export type PriceLoader = () => Promise<Record<string, number>>;

export class PriceCache {
  private prices: Map<string, number>;
  private loadedAt: number;
  private readonly loader: PriceLoader;
  private readonly maxAgeMs: number;
  private readonly now: () => number;

  constructor(loader: PriceLoader, maxAgeMs = 60_000, now = Date.now) {
    this.loader = loader;
    this.maxAgeMs = maxAgeMs;
    this.now = now;
  }

  private stale(): boolean {
    return this.prices === undefined || this.now() - this.loadedAt > this.maxAgeMs;
  }

  async refresh(): Promise<void> {
    this.prices = new Map(Object.entries(await this.loader()));
    this.loadedAt = this.now();
  }

  async price(sku: string): Promise<number> {
    if (this.stale()) await this.refresh();
    const cents = this.prices.get(sku);
    if (cents === undefined) throw new Error(`no price for ${sku}`);
    return cents;
  }

  /** Price, or `fallback` for an unknown SKU. */
  async priceOr(sku: string, fallback: number): Promise<number> {
    if (this.stale()) await this.refresh();
    return this.prices.has(sku) ? this.prices.get(sku) : fallback;
  }
}

export function withDiscount(this: void, cents: number, pct: number): number {
  return Math.round(cents * (1 - pct / 100));
}

export const formatters = {
  currency: "USD",
  format(cents) {
    return `${this.currency} ${(cents / 100).toFixed(2)}`;
  },
};
