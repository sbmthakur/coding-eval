# Solution

## Status
done

## What was wrong / what was added
`inventory.py` was a single 208-line module. It was split into a pure refactor: the
single file became a package `inventory/` with no behaviour changes. Code was moved
verbatim into `models.py` (errors, `Item`, `Inventory`), `storage.py` (`load`, `save`,
`import_csv`, `parse_money`, plus the shared `__version__` and `DEFAULT_DB` constants,
which live there because `save` stamps the schema version and the CLI default path is
the database path), `reports.py` (`format_money`, `low_stock`, `valuation_by_location`,
`render_table`, `stock_report`) and `cli.py` (`build_parser`, `main`). `__init__.py` only
re-exports the public names so every existing `from inventory import X` keeps working,
including `__version__` and `DEFAULT_DB`. `__main__.py` was added so `python -m inventory`
behaves exactly as before. `inventory.py` was removed.

## Files changed
- `inventory.py` — deleted (split into the package)
- `inventory/__init__.py` — new; docstring plus re-exports only, with `__all__`
- `inventory/__main__.py` — new; runs `main()` so `python -m inventory` works
- `inventory/models.py` — new; `InventoryError`, `UnknownSku`, `Item`, `Inventory`
- `inventory/storage.py` — new; `__version__`, `DEFAULT_DB`, `load`, `save`, `import_csv`, `parse_money`
- `inventory/reports.py` — new; `format_money`, `low_stock`, `valuation_by_location`, `render_table`, `stock_report`
- `inventory/cli.py` — new; `build_parser`, `main`

## Tests run
- `python3 -m unittest discover -s tests` — passed (4 tests OK)

## Assumptions
- `__version__` and `DEFAULT_DB` were placed in `inventory/storage.py` (the module that
  reads/writes the database) and are re-exported from `inventory`, since the task does not
  assign them to a specific submodule.
- `inventory/__main__.py` was added (not requested but required) so `python -m inventory`
  keeps working after removing `inventory.py`.
