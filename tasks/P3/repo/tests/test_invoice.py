import unittest

from invoice import Invoice, Line


def summary_lines(inv):
    """The Subtotal/Discount/Tax/Total lines, as {label: amount-string}."""
    out = {}
    for row in inv.render().splitlines()[1:]:
        label, *_, amount = row.split()
        if label in ("Subtotal", "Discount", "Tax", "Total"):
            out[label] = amount
    return out


class InvoiceTest(unittest.TestCase):
    def test_simple_invoice(self):
        inv = Invoice("A-1", [Line("Widget", "4.50", 2), Line("Gadget", "10.00", 1)], tax_pct="10")
        self.assertEqual(summary_lines(inv), {"Subtotal": "19.00", "Tax": "1.90", "Total": "20.90"})

    def test_discount_applies_before_tax(self):
        inv = Invoice("A-2", [Line("Widget", "100.00", 1)], discount_pct="10", tax_pct="10")
        self.assertEqual(summary_lines(inv),
                         {"Subtotal": "100.00", "Discount": "-10.00", "Tax": "9.00", "Total": "99.00"})

    def test_tax_rounds_half_up(self):
        inv = Invoice("A-3", [Line("Service", "10.00", 1)], tax_pct="6.25")
        self.assertEqual(summary_lines(inv)["Tax"], "0.63")
        self.assertEqual(summary_lines(inv)["Total"], "10.63")

    def test_render_header_and_lines(self):
        inv = Invoice("A-4", [Line("Widget", "4.50", 2)])
        rows = inv.render().splitlines()
        self.assertEqual(rows[0], "Invoice A-4")
        self.assertIn("Widget", rows[1])
        self.assertTrue(rows[1].endswith("9.00"))


if __name__ == "__main__":
    unittest.main()
