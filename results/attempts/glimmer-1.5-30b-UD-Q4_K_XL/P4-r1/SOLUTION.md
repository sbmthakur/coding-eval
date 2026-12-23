# Solution

## Status
done

## What was wrong / what was added
Pure refactor: split the single `inventory.py` module into an `inventory/` package, moving each section verbatim to its designated submodule (`models`, `storage`, `reports`, `cli`) and rewiring imports to relative imports between submodules. Added `inventory/__init__.py` that only re-exports all public names (including `__version__` and `DEFAULT_DB`, which are defined in `models.py` to avoid circular imports) and `inventory/__main__.py` so `python -m inventory` behaves exactly as before. Removed `inventory.py`. No behaviour, output, or error handling was changed.

## Files changed
- `inventory/models.py` — added: `InventoryError`, `UnknownSku`, `Item`, `Inventory`, plus `__version__` and `DEFAULT_DB` definitions
- `inventory/storage.py` — added: `load`, `save`, `import_csv`, `parse_money` (imports model types and `__version__` from `.models`)
- `inventory/reports.py` — added: `format_money`, `low_stock`, `valuation_by_location`, `render_table`, `stock_report`
- `inventory/cli.py` — added: `build_parser`, `main` (imports from `.models`, `.reports`, `.storage`)
- `inventory/__init__.py` — added: re-exports only, plus `__all__`
- `inventory/__main__.py` — added: entry point calling `sys.exit(main())` for `python -m inventory`
- `inventory.py` — removed

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (4 tests)
- `python3 -m inventory --help` — passed (exit 0, output unchanged)
- `python3 -m inventory --version` — passed (prints `inventory 1.4.0`)
- Manual CLI checks via subprocess (`import`, `report`, `low`, `locations`, `move`, empty DB, error cases) and import/identity checks (`inventory.X is inventory.<submodule>.X` for all public names) — passed

## Assumptions
- `__version__` and `DEFAULT_DB` are defined in `models.py` (the base submodule that everything else can import without cycles) and re-exported from `inventory/__init__.py`; `storage.py` and `cli.py` import them from `.models`, so they remain accessible from those submodules too.
- `python -m inventory` is provided by a new `inventory/__main__.py`, since `python -m` on a package requires one.
