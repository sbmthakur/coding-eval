# Solution

## Status
done

## What was wrong / what was added
`inventory.py` (208 lines) was split into the `inventory/` package with the
requested submodules: `models.py` (`InventoryError`, `UnknownSku`, `Item`,
`Inventory`), `storage.py` (`load`, `save`, `import_csv`, `parse_money`),
`reports.py` (`format_money`, `low_stock`, `valuation_by_location`,
`render_table`, `stock_report`), and `cli.py` (`build_parser`, `main`).
`__version__` and `DEFAULT_DB` are defined in `models.py` and re-exported by
`__init__.py`; `__main__.py` preserves the `python -m inventory ...` entry
point. `inventory.py` was removed. This is a pure refactor: every function and
class was moved verbatim, with cross-submodule imports only (`models` has no
internal deps, `storage` imports from `models`, `reports` is self-contained,
`cli` imports from `models`/`storage`/`reports`), so no circular imports and
no behavior change.

## Files changed
- `/work/inventory/models.py` — new; holds model classes plus `__version__`/`DEFAULT_DB`
- `/work/inventory/storage.py` — new; `load`, `save`, `import_csv`, `parse_money`
- `/work/inventory/reports.py` — new; `format_money`, `low_stock`,
  `valuation_by_location`, `render_table`, `stock_report`
- `/work/inventory/cli.py` — new; `build_parser`, `main`
- `/work/inventory/__init__.py` — new; re-exports all public names so old
  `from inventory import X` imports (including `__version__`, `DEFAULT_DB`)
  keep working
- `/work/inventory/__main__.py` — new; `sys.exit(main())` entry for `-m`
- `/work/inventory.py` — deleted

## Tests run
- `python3 -m unittest discover -s tests` — 4 tests passed (model, money, CLI
  report, CLI low/move error)
- Behavior diff against the original `inventory.py` (restored from git) for
  `--version`, `--help`, `report`, `low`, `locations`, `import`, `move`
  (success and negative-guard error paths): identical stdout/stderr/rc and
  byte-identical saved JSON

## Assumptions
- `python -m inventory` previously worked only because `inventory.py` sat in
  the working directory; the package equivalent (`inventory/__main__.py`) was
  added so it keeps working from any directory.
- `__version__` and `DEFAULT_DB` live in `models.py` (rather than `__init__.py`)
  purely to keep the four specified submodules free of circular imports; they
  are still re-exported from the package top level.
