import os
import subprocess
import sys
import tempfile
import unittest

from inventory import Inventory, InventoryError, Item, UnknownSku, format_money, parse_money

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def cli(db, *args):
    return subprocess.run([sys.executable, "-m", "inventory", "--db", db, *args],
                          cwd=ROOT, capture_output=True, text=True)


class ModelTest(unittest.TestCase):
    def test_move_and_negative_guard(self):
        inv = Inventory([Item("X", "x", 100, stock={"A": 5})])
        inv.move("X", "A", "B", 3)
        self.assertEqual(inv.get("X").stock, {"A": 2, "B": 3})
        with self.assertRaises(InventoryError):
            inv.move("X", "A", "B", 3)
        with self.assertRaises(UnknownSku):
            inv.get("nope")

    def test_money(self):
        self.assertEqual(parse_money("$89.5"), 8950)
        self.assertEqual(parse_money("3.2"), 320)
        self.assertEqual(format_money(123456), "$1,234.56")


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "inv.json")
        self.assertEqual(cli(self.db, "import", os.path.join(HERE, "stock.csv")).stdout, "imported 6 rows\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_report(self):
        self.assertEqual(cli(self.db, "report").stdout, (
            "SKU        Name                Qty   Value  \n"
            "---------  ------------------  ----  -------\n"
            "BOLT-M6    M6 bolt             1500  $180.00\n"
            "DRILL-18V  18V cordless drill  6     $537.00\n"
            "GLOVE-L    Work gloves (L)     48    $153.60\n"
            "NUT-M6     M6 nut              350   $17.50 \n"
        ))

    def test_low_and_move_error(self):
        self.assertIn("NUT-M6", cli(self.db, "low").stdout)
        r = cli(self.db, "move", "DRILL-18V", "C3", "A1", "5")
        self.assertEqual(r.returncode, 2)
        self.assertIn("would go negative", r.stderr)


if __name__ == "__main__":
    unittest.main()
