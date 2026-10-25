# Solution

## Status
done

## What was wrong / what was added
Pure refactor: the single 208-line `inventory.py` module was split into a package
`inventory/` with one submodule per concern, copying the code verbatim so no
behaviour changed. `inventory/__init__.py` keeps the package-level constants
(`__version__`, `DEFAULT_DB`) and re-exports every public name, so all existing
`from inventory import X` statements keep working. A new `inventory/__main__.py`
makes `python -m inventory ...` behave exactly as before. `inventory.py` was
removed.

## Files changed
- `inventory.py` — removed (content moved into the package below)
- `inventory/__init__.py` — new: docstring, `__version__`, `DEFAULT_DB`, re-exports of all public names
- `inventory/models.py` — new: `InventoryError`, `UnknownSku`, `Item`, `Inventory`
- `inventory/storage.py` — new: `load`, `save`, `import_csv`, `parse_money`
- `inventory/reports.py` — new: `format_money`, `low_stock`, `valuation_by_location`, `render_table`, `stock_report`
- `inventory/cli.py` — new: `build_parser`, `main`
- `inventory/__main__.py` — new: entry point for `python -m inventory` (calls `cli.main`)

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (4 tests OK)
- Manual CLI smoke test from repo root: `import`, `report`, `low`, `locations`,
  `move` (success and negative-stock error, exit code 2), `--version`, `--help`,
  and the `INVENTORY_DB` env var all behave as before

## Assumptions
- `__version__` and `DEFAULT_DB` are defined in `inventory/__init__.py` (they are
  package-level constants, not listed in any submodule); submodules import them
  from the package. `__init__.py` contains no logic beyond these two constants
  and re-export imports.
- `__main__.py` was added (not listed in the task) because `python -m inventory`
  on a package requires it.
