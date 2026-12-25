# Solution

## Status
done

## What was wrong / what was added
`inventory.py` was a single 208-line module. It is now a package `inventory/` with four submodules plus an entry point, and `inventory.py` has been removed:

- `inventory/models.py` — `InventoryError`, `UnknownSku`, `Item`, `Inventory`. Also holds `__version__` (`"1.4.0"`) and `DEFAULT_DB` (`"inventory.json"`), defined here (the package `__init__` may only re-export) and re-exported by `inventory/__init__.py`.
- `inventory/storage.py` — `load`, `save`, `import_csv`, `parse_money`. `save` still stamps the JSON with `__version__`.
- `inventory/reports.py` — `format_money`, `low_stock`, `valuation_by_location`, `render_table`, `stock_report`.
- `inventory/cli.py` — `build_parser`, `main`; `prog="inventory"` and the `--version` string are unchanged.
- `inventory/__init__.py` — only re-exports the full public API (all model/storage/report/CLI names, `__version__`, `DEFAULT_DB`), so every existing `from inventory import X` still works.
- `inventory/__main__.py` — makes `python -m inventory ...` dispatch to `main()`, matching the old `if __name__ == "__main__"` hook.

No behaviour changes: code was moved verbatim between modules (imports adjusted, no logic touched). `python -m inventory ...` behaves exactly as before.

## Files changed
- Deleted `inventory.py`.
- Added `inventory/__init__.py`, `inventory/__main__.py`, `inventory/models.py`, `inventory/storage.py`, `inventory/reports.py`, `inventory/cli.py`.

## Tests run
- `python3 -m unittest discover -s tests -v` — 4 tests, all passed (model, money, CLI report, CLI low/move error).
- Compared against a pristine copy of the original `inventory.py` run as `python -m inventory`: stdout, stderr and exit codes were identical across `--version`, `--help`, no-args, `report`/`low`/`locations` on an empty DB, `import` (incl. re-import into an existing DB), `move` success/zero-location/unknown-SKU/negative-guard, and the `INVENTORY_DB` env default; the resulting JSON files were byte-identical.

## Assumptions
- `__version__` and `DEFAULT_DB` must stay importable from `inventory`, and `__init__.py` may only re-export, so they are defined in `inventory/models.py` and re-exported (rather than living in `__init__.py` itself).
- `python -m inventory.py`-style direct script execution is not supported by a package; the equivalent is `python -m inventory`, which is what the tests use.