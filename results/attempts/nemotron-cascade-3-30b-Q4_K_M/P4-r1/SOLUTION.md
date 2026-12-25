# Solution

## Status
done

## What was wrong / what was added
`inventory.py` (208 lines) was split into the `inventory/` package with four submodules, each containing only the code assigned to it:

- `inventory/models.py` — `InventoryError`, `UnknownSku`, `Item`, `Inventory`, plus `__version__` and `DEFAULT_DB` (moved here as the package's constants; `save` writes the same `1.4.0` version into the JSON and `--version` prints the same string).
- `inventory/storage.py` — `load`, `save`, `import_csv`, `parse_money` (verbatim logic; only imports moved: `asdict` from dataclasses, `__version__` from `models`).
- `inventory/reports.py` — `format_money`, `low_stock`, `valuation_by_location`, `render_table`, `stock_report` (verbatim).
- `inventory/cli.py` — `build_parser`, `main` (verbatim; imports `DEFAULT_DB`, `__version__`, `InventoryError` from `models` and the report/storage helpers).
- `inventory/__init__.py` — re-exports the full public API so every existing `from inventory import X` keeps working, including `__version__` and `DEFAULT_DB`. It only imports, nothing else.
- `inventory/__main__.py` — added so `python -m inventory ...` runs `main()` (this was the module-level `if __name__ == "__main__"` block before; `prog="inventory"` was already hardcoded, so usage/help output is unchanged).
- `inventory.py` — removed.

## Files changed
- Deleted `inventory.py`.
- Added `inventory/__init__.py`, `inventory/__main__.py`, `inventory/models.py`, `inventory/storage.py`, `inventory/reports.py`, `inventory/cli.py`.

## Tests run
- `python3 -m unittest discover -s tests` — 4 tests, all passed.
- Parity harness against the original module (run as a script): `--version`, `--help`, `report`, `low`, `locations`, `move` error path (rc 2 + stderr), CSV import stdout, and the resulting `inventory.json` bytes — all identical, including the `"version": "1.4.0"` field written by `save`.
- `python3 -m py_compile` on all six package files — clean.

## Assumptions
- `__version__` and `DEFAULT_DB` are defined in `models.py` and re-exported by `__init__.py`; this keeps submodule import order free of circular imports (cli.py imports directly from `models.py`, never from the package `__init__.py`).
- `python -m inventory` needs `__main__.py` because executing a package requires it; the CLI module itself is unchanged.
