# Solution

## Status
done

## What was wrong / what was added
No bug — this was a pure refactor. `inventory.py` was split into an `inventory/` package with the assigned submodules. No behaviour changed: all code was moved verbatim into `models.py`, `storage.py`, `reports.py` and `cli.py`, `inventory/__init__.py` only re-exports (including `__version__` and `DEFAULT_DB`), and a new `inventory/__main__.py` preserves `python -m inventory ...`. `inventory.py` was removed.

## Files changed
- `inventory/models.py` — `InventoryError`, `UnknownSku`, `Item`, `Inventory`
- `inventory/storage.py` — `load`, `save`, `import_csv`, `parse_money` (defines `__version__`, recorded in saved JSON)
- `inventory/reports.py` — `format_money`, `low_stock`, `valuation_by_location`, `render_table`, `stock_report`
- `inventory/cli.py` — `build_parser`, `main` (defines `DEFAULT_DB`)
- `inventory/__init__.py` — re-exports only; `__version__` and `DEFAULT_DB` re-exported from `storage`/`cli`
- `inventory/__main__.py` — runs `main()` so `python -m inventory` works as before
- `inventory.py` — deleted

## Tests run
- `python3 -m unittest discover -s tests` — passed (4 tests, OK)

## Assumptions
- `__version__` lives in `storage.py` (where `save()` writes it) and `DEFAULT_DB` in `cli.py` (its only use site); both are re-exported from the package root so `from inventory import __version__` / `DEFAULT_DB` keep working. Importing `__version__` into `cli.py` would create a cycle, so it stays in `storage.py`.
