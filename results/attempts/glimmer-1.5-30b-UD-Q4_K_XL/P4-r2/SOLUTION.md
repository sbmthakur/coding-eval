# Solution

## Status
done

## What was wrong / what was added
`inventory.py` was a single 208-line module. Split it verbatim into an `inventory/` package: `models.py` (errors, `Item`, `Inventory`, plus `__version__`/`DEFAULT_DB` as the lowest-level module so other submodules can import them without cycles), `storage.py` (`load`/`save`/`import_csv`/`parse_money`), `reports.py` (formatting/report helpers), and `cli.py` (`build_parser`/`main`). Added `__init__.py` containing only re-exports (plus `__all__`) and `__main__.py` delegating to `cli.main` so `python -m inventory` behaves exactly as before. Removed `inventory.py`. No logic was changed.

## Files changed
- `inventory/models.py` — added: `InventoryError`, `UnknownSku`, `Item`, `Inventory`, `__version__`, `DEFAULT_DB`
- `inventory/storage.py` — added: `load`, `save`, `import_csv`, `parse_money`
- `inventory/reports.py` — added: `format_money`, `low_stock`, `valuation_by_location`, `render_table`, `stock_report`
- `inventory/cli.py` — added: `build_parser`, `main`
- `inventory/__init__.py` — added: re-exports of all public names including `__version__` and `DEFAULT_DB`, plus `__all__`
- `inventory/__main__.py` — added: `sys.exit(main())` entry point for `python -m inventory`
- `inventory.py` — removed

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (4 tests)
- `python3 -m inventory --help` and `python3 -m inventory --version` — passed, output identical to before
- Manual checks: top-level and submodule imports are identical objects, `from inventory import *`, and end-to-end CLI `import`/`report`/`low`/`locations`/`move` (including error exit code 2 and `INVENTORY_DB` env var) — passed

## Assumptions
- `__version__` and `DEFAULT_DB` are defined in `models.py` (the dependency-free base module) and re-exported from `__init__.py`, so `__init__.py` only re-exports. Internal placement is invisible through the public API.
- A `__main__.py` was required for `python -m inventory` to keep working after removing `inventory.py`, even though it was not listed explicitly.
