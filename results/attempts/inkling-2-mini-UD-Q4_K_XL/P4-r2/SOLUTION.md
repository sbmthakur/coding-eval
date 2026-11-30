# Solution

## Status
done

## What was wrong / what was added
`inventory.py` was a single flat module. It is now a package `inventory/` whose four submodules hold the code verbatim (only imports adjusted):
- `models.py` — `InventoryError`, `UnknownSku`, `Item`, `Inventory`
- `storage.py` — `load`, `save`, `import_csv`, `parse_money` (plus the `__version__` and `DEFAULT_DB` constants that `save`/`build_parser` need)
- `reports.py` — `format_money`, `low_stock`, `valuation_by_location`, `render_table`, `stock_report`
- `cli.py` — `build_parser`, `main`

`__init__.py` only re-exports every previous top-level name (including `__version__` and `DEFAULT_DB`), so `from inventory import X` keeps working. A new `__main__.py` calls the same `main()` so `python -m inventory ...` behaves exactly as before. `inventory.py` was removed. No behaviour changes.

## Files changed
- `inventory/models.py` — new; error classes and the data model
- `inventory/storage.py` — new; load/save/CSV import/money parsing; defines `__version__` and `DEFAULT_DB`
- `inventory/reports.py` — new; money formatting, low-stock, valuation, table rendering, stock report
- `inventory/cli.py` — new; argparse setup and CLI entry point
- `inventory/__init__.py` — new; re-exports only
- `inventory/__main__.py` — new; enables `python -m inventory`
- `inventory.py` — deleted

## Tests run
- `python3 -m unittest discover -s tests` — passed (4 tests)
- `python3 -m inventory --version`, `import`, `report`, `low`, `locations`, `move` (success and error paths) — output and exit codes identical to the pre-refactor `inventory.py` from git (verified side by side)

## Assumptions
- `__version__` and `DEFAULT_DB` are defined in `inventory/storage.py` (storage writes `__version__` into the JSON; `DEFAULT_DB` is the default database path) and only re-exported by `__init__.py`, since the task requires `__init__.py` to contain only re-exports.
- `__main__.py` is kept minimal and mirrors the original `if __name__ == "__main__": sys.exit(main())` guard.
