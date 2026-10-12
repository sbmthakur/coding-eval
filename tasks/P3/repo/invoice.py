"""Invoice totals.

Rules (from finance):
  * A line's amount is unit price x quantity.
  * Subtotal is the sum of line amounts.
  * Discount is `discount_pct` percent of the subtotal, rounded to the cent.
  * Tax is `tax_pct` percent of (subtotal - discount), rounded to the cent.
  * Total is subtotal - discount + tax.
  * Rounding to the cent is half-up: 0.625 -> 0.63.

Prices and percentages arrive as strings straight from the order form,
e.g. "19.99" and "8.25".
"""


class Line:
    def __init__(self, description, unit_price, quantity):
        self.description = description
        self.unit_price = float(unit_price)
        self.quantity = int(quantity)

    @property
    def amount(self):
        return self.unit_price * self.quantity


class Invoice:
    def __init__(self, number, lines, discount_pct="0", tax_pct="0"):
        self.number = number
        self.lines = list(lines)
        self.discount_pct = float(discount_pct)
        self.tax_pct = float(tax_pct)

    def totals(self):
        subtotal = sum(line.amount for line in self.lines)
        discount = round(subtotal * self.discount_pct / 100, 2)
        tax = round((subtotal - discount) * self.tax_pct / 100, 2)
        total = subtotal - discount + tax
        return {"subtotal": subtotal, "discount": discount, "tax": tax, "total": total}

    def render(self):
        t = self.totals()
        out = [f"Invoice {self.number}"]
        for line in self.lines:
            out.append(f"  {line.description:<20} {line.quantity:>3} x {line.unit_price:>8.2f} = {line.amount:>9.2f}")
        out.append(f"  {'Subtotal':<36} {t['subtotal']:>9.2f}")
        if t["discount"]:
            out.append(f"  {'Discount':<36} {-t['discount']:>9.2f}")
        out.append(f"  {'Tax':<36} {t['tax']:>9.2f}")
        out.append(f"  {'Total':<36} {t['total']:>9.2f}")
        return "\n".join(out)
