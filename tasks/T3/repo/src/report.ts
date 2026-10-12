// Monthly order report. Written before the project turned on `strict`.

export interface Customer {
  id: string;
  name: string;
  tier: "standard" | "gold";
}

export interface Order {
  id: string;
  customerId: string;
  placedAt: Date;
  shippedAt: Date | null;
  lines: { sku: string; qty: number; unitCents: number }[];
}

export interface ReportRow {
  orderId: string;
  customer: string;
  totalCents: number;
  shipped: string;
}

export function parseOrderRow(row) {
  const [id, customerId, placed, shipped, ...lineParts] = row.split(",");
  const lines = lineParts.map((part) => {
    const [sku, qty, unit] = part.split(":");
    return { sku, qty: Number(qty), unitCents: Number(unit) };
  });
  return {
    id,
    customerId,
    placedAt: new Date(placed),
    shippedAt: shipped ? new Date(shipped) : null,
    lines,
  };
}

export function orderTotal(order: Order): number {
  let total = 0;
  for (const line of order.lines) total += line.qty * line.unitCents;
  return total;
}

function formatDate(d: Date): string {
  return d.toISOString().slice(0, 10);
}

export function describeShipping(order: Order): string {
  return order.shippedAt === null ? "not shipped" : formatDate(order.shippedAt);
}

export function customerName(customers: Customer[], id: string): string {
  const customer = customers.find((c) => c.id === id);
  return customer ? customer.name : `unknown (${id})`;
}

export function buildReport(orders: Order[], customers: Customer[]): ReportRow[] {
  return orders.map((order) => ({
    orderId: order.id,
    customer: customerName(customers, order.customerId),
    totalCents: orderTotal(order),
    shipped: describeShipping(order),
  }));
}

export function totalsByTier(orders: Order[], customers: Customer[]) {
  const totals = {};
  for (const order of orders) {
    const tier = customers.find((c) => c.id === order.customerId).tier;
    totals[tier] = (totals[tier] || 0) + orderTotal(order);
  }
  return totals;
}

export function safeParse(rows: string[]): { orders: Order[]; errors: string[] } {
  const orders: Order[] = [];
  const errors: string[] = [];
  for (const row of rows) {
    try {
      const order = parseOrderRow(row);
      if (Number.isNaN(order.placedAt.getTime())) throw new Error(`bad date in ${order.id}`);
      orders.push(order);
    } catch (e) {
      errors.push(e.message);
    }
  }
  return { orders, errors };
}
