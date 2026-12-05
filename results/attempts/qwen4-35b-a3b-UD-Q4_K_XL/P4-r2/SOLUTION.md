# Solution

## Status
done

## What was wrong / what was added
`inventory.py` was a single ~210-line module mixing the data model, storage, reports and CLI. It was split into an `inventory/` package with `models.py` (InventoryError, UnknownSku, Item, Inventory), `storage.py` (load, save, import_csv, parse_money), `reports.py` (format_money, low_stock, valuation_by_location, render_table, stock_report), `cli.py` (build_parser, main), plus `__main__.py` so `python -m inventory ...` behaves exactly as before. `__init__.py` contains only re-exports (with `__all__`) of every public name from the original module, including `__version__` and `DEFAULT_DB`. The old `inventory.py` was removed. Code was moved verbatim; no behaviour changes.

## Files changed
- `inventory/models.py` — added: `InventoryError`, `UnknownSku`, `Item`, `Inventory` (moved verbatim)
- `inventory/storage.py` — added: `load`, `save`, `import_csv`, `parse_money` plus the `__version__` and `DEFAULT_DB` constants (see Assumptions)
- `inventory/reports.py` — added: `format_money`, `low_stock`, `valuation_by_location`, `render_table`, `stock_report`
- `inventory/cli.py` — added: `build_parser`, `main`, importing from the sibling submodules
- `inventory/__init__.py` — added: re-exports only (all public names incl. `__version__`, `DEFAULT_DB`) with `__all__`
- `inventory/__main__.py` — added: `sys.exit(main())` entry point for `python -m inventory`
- `inventory.py` — removed (split into the package above)

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (4 tests, OK)
- Manual CLI smoke test (`python -m inventory --version/--help/import/report/low/locations/move`, error path exit code 2, no-args exit code 2) — identical output and exit codes to the original behaviour
- Import smoke test for every public name via `from inventory import ...` and per-submodule imports — passed

## Assumptions
- The task did not say which submodule should define `__version__` and `DEFAULT_DB`; since `__init__.py` must only re-export, both constants live in `storage.py` (they describe the on-disk database: its default file name and the schema version `save` writes), and `cli.py`/`__init__.py` import them from there.
- `__init__.py` includes an `__all__` listing the original module's public names; this is a re-export aid, not new behaviour.
