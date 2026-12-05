# Solution

## Status
done

## What was wrong / what was added
`inventory.py` was a single ~210-line module mixing the data model, storage, reports and CLI. It was split into an `inventory/` package with the four requested submodules (`models.py`, `storage.py`, `reports.py`, `cli.py`), moving each section's code verbatim. `inventory/__init__.py` contains only re-exports (plus `__all__`), so every `from inventory import X` — including `__version__` and `DEFAULT_DB` — keeps working, and `inventory/__main__.py` reproduces the old `if __name__ == "__main__": sys.exit(main())` entry point so `python -m inventory ...` behaves exactly as before. The old `inventory.py` was removed. This is a pure refactor with no behaviour changes; an A/B run of the old module vs. the new package over import/report/low/locations/move/error/version/help/no-arg/bad-command/missing-file cases produced byte-identical stdout, stderr messages, exit codes and saved-DB JSON (the only diff is traceback file paths/line numbers for the uncaught `FileNotFoundError` case, which is inherent to splitting the file).

## Files changed
- `inventory/models.py` — new; `InventoryError`, `UnknownSku`, `Item`, `Inventory` moved verbatim, plus the package constants `__version__` and `DEFAULT_DB` (see Assumptions).
- `inventory/storage.py` — new; `load`, `save`, `import_csv`, `parse_money` moved verbatim, importing `Inventory`, `Item`, `__version__` from `.models`.
- `inventory/reports.py` — new; `format_money`, `low_stock`, `valuation_by_location`, `render_table`, `stock_report` moved verbatim (no internal imports needed).
- `inventory/cli.py` — new; `build_parser`, `main` moved verbatim, importing from `.models`, `.storage`, `.reports`.
- `inventory/__init__.py` — new; re-exports only (all public names incl. `__version__` and `DEFAULT_DB`) with an `__all__` list; keeps the original module docstring.
- `inventory/__main__.py` — new; `sys.exit(main())` entry point so `python -m inventory` works as before.
- `inventory.py` — removed.

## Tests run
- `python3 -m unittest discover -s tests` — passed (4 tests, OK)
- A/B differential run of old `inventory.py` (from git HEAD) vs. new package via `python -m inventory` covering import/report/low/locations/move/negative-guard/unknown-SKU/zero-quantity/version/help/no-args/bad-command/missing-CSV/INVENTORY_DB-env cases and the saved JSON — identical output except traceback file paths for the uncaught missing-file case
- Inline re-export check script (all 17 public names importable from `inventory`, `__version__ == "1.4.0"`, `DEFAULT_DB == "inventory.json"`, submodule attribution and identity, save/load round-trip) — passed

## Assumptions
- `__version__` and `DEFAULT_DB` are not assigned to any of the four listed submodules in the task, but `__init__.py` must be re-export only, so they are defined in `models.py` (the dependency-free base module that `storage.py` and `cli.py` already import from, avoiding circular imports) and re-exported from `__init__.py`.
- Added `inventory/__main__.py`: required for `python -m inventory` to run a package at all; it only contains the `sys.exit(main())` block from the old module's `__main__` guard.
