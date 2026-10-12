"""Warehouse inventory: data model, JSON/CSV storage, reports and a CLI.

Run as `python -m inventory <command> ...`; see `--help`.
"""
import argparse
import csv
import json
import os
import sys
from dataclasses import asdict, dataclass, field

__version__ = "1.4.0"

DEFAULT_DB = "inventory.json"


# ---------------------------------------------------------------- model ----

class InventoryError(Exception):
    """Base error for inventory operations."""


class UnknownSku(InventoryError):
    def __init__(self, sku):
        super().__init__(f"unknown SKU: {sku}")
        self.sku = sku


@dataclass
class Item:
    sku: str
    name: str
    unit_cost_cents: int
    reorder_level: int = 0
    stock: dict = field(default_factory=dict)  # location -> quantity

    @property
    def total_quantity(self):
        return sum(self.stock.values())

    @property
    def value_cents(self):
        return self.total_quantity * self.unit_cost_cents

    def needs_reorder(self):
        return self.total_quantity <= self.reorder_level


class Inventory:
    def __init__(self, items=None):
        self.items = {item.sku: item for item in (items or [])}

    def add(self, item):
        if item.sku in self.items:
            raise InventoryError(f"duplicate SKU: {item.sku}")
        self.items[item.sku] = item

    def get(self, sku):
        try:
            return self.items[sku]
        except KeyError:
            raise UnknownSku(sku) from None

    def adjust(self, sku, location, delta):
        item = self.get(sku)
        new = item.stock.get(location, 0) + delta
        if new < 0:
            raise InventoryError(f"{sku} at {location} would go negative ({new})")
        if new == 0:
            item.stock.pop(location, None)
        else:
            item.stock[location] = new
        return new

    def move(self, sku, src, dst, quantity):
        if quantity <= 0:
            raise InventoryError("quantity must be positive")
        self.adjust(sku, src, -quantity)
        self.adjust(sku, dst, quantity)

    def locations(self):
        return sorted({loc for item in self.items.values() for loc in item.stock})


# -------------------------------------------------------------- storage ----

def load(path):
    if not os.path.exists(path):
        return Inventory()
    with open(path) as f:
        data = json.load(f)
    return Inventory(Item(**raw) for raw in data["items"])


def save(inventory, path):
    data = {"version": __version__,
            "items": [asdict(item) for item in sorted(inventory.items.values(), key=lambda i: i.sku)]}
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2, sort_keys=True)
        f.write("\n")
    os.replace(tmp, path)


def import_csv(inventory, path):
    """Rows: sku,name,unit_cost,reorder_level,location,quantity. Returns rows imported."""
    count = 0
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            sku = row["sku"].strip()
            if sku not in inventory.items:
                inventory.add(Item(sku=sku, name=row["name"].strip(),
                                   unit_cost_cents=parse_money(row["unit_cost"]),
                                   reorder_level=int(row.get("reorder_level") or 0)))
            inventory.adjust(sku, row["location"].strip(), int(row["quantity"]))
            count += 1
    return count


def parse_money(text):
    text = text.strip().lstrip("$")
    whole, _, frac = text.partition(".")
    frac = (frac + "00")[:2]
    return int(whole or 0) * 100 + int(frac)


# -------------------------------------------------------------- reports ----

def format_money(cents):
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}${cents // 100:,}.{cents % 100:02d}"


def low_stock(inventory):
    return sorted((i for i in inventory.items.values() if i.needs_reorder()), key=lambda i: i.sku)


def valuation_by_location(inventory):
    totals = {}
    for item in inventory.items.values():
        for loc, qty in item.stock.items():
            totals[loc] = totals.get(loc, 0) + qty * item.unit_cost_cents
    return dict(sorted(totals.items()))


def render_table(headers, rows):
    widths = [max(len(str(c)) for c in col) for col in zip(headers, *rows)]
    fmt = "  ".join(f"{{:<{w}}}" for w in widths)
    out = [fmt.format(*headers), fmt.format(*("-" * w for w in widths))]
    out += [fmt.format(*map(str, row)) for row in rows]
    return "\n".join(out)


def stock_report(inventory):
    rows = [(i.sku, i.name, i.total_quantity, format_money(i.value_cents))
            for i in sorted(inventory.items.values(), key=lambda i: i.sku)]
    return render_table(("SKU", "Name", "Qty", "Value"), rows)


# ------------------------------------------------------------------ cli ----

def build_parser():
    ap = argparse.ArgumentParser(prog="inventory", description="Warehouse inventory tool")
    ap.add_argument("--db", default=os.environ.get("INVENTORY_DB", DEFAULT_DB))
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("report", help="stock and value per SKU")
    sub.add_parser("low", help="SKUs at or below their reorder level")
    sub.add_parser("locations", help="stock value per location")
    p = sub.add_parser("import", help="import a CSV file")
    p.add_argument("csv")
    p = sub.add_parser("move", help="move stock between locations")
    p.add_argument("sku")
    p.add_argument("src")
    p.add_argument("dst")
    p.add_argument("quantity", type=int)
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    inv = load(args.db)
    try:
        if args.command == "report":
            print(stock_report(inv))
        elif args.command == "low":
            rows = [(i.sku, i.total_quantity, i.reorder_level) for i in low_stock(inv)]
            print(render_table(("SKU", "Qty", "Reorder at"), rows) if rows else "nothing to reorder")
        elif args.command == "locations":
            rows = [(loc, format_money(v)) for loc, v in valuation_by_location(inv).items()]
            print(render_table(("Location", "Value"), rows))
        elif args.command == "import":
            n = import_csv(inv, args.csv)
            save(inv, args.db)
            print(f"imported {n} rows")
        elif args.command == "move":
            inv.move(args.sku, args.src, args.dst, args.quantity)
            save(inv, args.db)
            print(f"moved {args.quantity} x {args.sku}: {args.src} -> {args.dst}")
    except InventoryError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
