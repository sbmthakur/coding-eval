# Solution

## Status
done

## What was wrong / what was added
No behaviour bug — `inventory.py` was a single monolithic module. It was split into the `inventory/` package (`models.py`, `storage.py`, `reports.py`, `cli.py`) with code moved verbatim and only imports rewired. `inventory/__init__.py` only re-exports every public name (including `__version__` and `DEFAULT_DB`, canonically defined in `models.py` and imported by `storage.py`/`cli.py` where needed), and a new `inventory/__main__.py` preserves `python -m inventory` behaviour. The old `inventory.py` was removed.

## Files changed
- `inventory/models.py` — `InventoryError`, `UnknownSku`, `Item`, `Inventory`, plus `__version__` and `DEFAULT_DB`
- `inventory/storage.py` — `load`, `save`, `import_csv`, `parse_money`
- `inventory/reports.py` — `format_money`, `low_stock`, `valuation_by_location`, `render_table`, `stock_report`
- `inventory/cli.py` — `build_parser`, `main`
- `inventory/__main__.py` — entry point delegating to `cli.main` (preserves `python -m inventory`)
- `inventory/__init__.py` — re-exports only
- `inventory.py` — removed

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (4 tests)
- Manual checks: top-level and submodule imports, `--help`/`--version`, `INVENTORY_DB`, and CLI `import`/`locations`/`low`/`move` round-trip — passed

## Assumptions
- `__version__` and `DEFAULT_DB` live canonically in `models.py` (the task's submodule lists do not assign them); they are re-exported from `inventory/__init__.py` and imported by `storage.py`/`cli.py` where used, so `from inventory import ...` and submodule imports all work.
