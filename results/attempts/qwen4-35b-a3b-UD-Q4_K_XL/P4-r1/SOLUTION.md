# Solution

## Status
done

## What was wrong / what was added
`inventory.py` was a single ~210-line module mixing the data model, storage,
reports and CLI. It was split into an `inventory/` package with submodules
`models.py` (`InventoryError`, `UnknownSku`, `Item`, `Inventory`),
`storage.py` (`load`, `save`, `import_csv`, `parse_money`, plus the
`__version__` and `DEFAULT_DB` constants they use), `reports.py`
(`format_money`, `low_stock`, `valuation_by_location`, `render_table`,
`stock_report`) and `cli.py` (`build_parser`, `main`).
`inventory/__init__.py` only re-exports every public name (including
`__version__` and `DEFAULT_DB`), so all existing `from inventory import X`
statements keep working. `inventory/__main__.py` replaces the old
`if __name__ == "__main__"` block so `python -m inventory ...` behaves
exactly as before. The old `inventory.py` was removed. Pure refactor: code
was moved verbatim, no behaviour changes.

## Files changed
- `inventory/models.py` — added: exception classes, `Item` and `Inventory` (moved verbatim from `inventory.py`)
- `inventory/storage.py` — added: `load`, `save`, `import_csv`, `parse_money` and the `__version__`/`DEFAULT_DB` constants (moved verbatim)
- `inventory/reports.py` — added: `format_money`, `low_stock`, `valuation_by_location`, `render_table`, `stock_report` (moved verbatim)
- `inventory/cli.py` — added: `build_parser`, `main` with imports wired to the new submodules
- `inventory/__init__.py` — added: package docstring plus re-exports of all public names from the four submodules
- `inventory/__main__.py` — added: `sys.exit(main())` entry point for `python -m inventory`
- `inventory.py` — removed (replaced by the package)

## Tests run
- `python3 -m unittest discover -s tests` — passed (4 tests, OK)
- `python3 -m inventory --version` / `--help` / no-args — passed (outputs and exit codes unchanged; no-args exits 2 with argparse usage error)
- End-to-end CLI check (`import`, `report`, `low`, `locations`, failed `move`, unknown-SKU `move`, `INVENTORY_DB` env var, saved JSON with `"version": "1.4.0"`) — passed, outputs identical to expected

## Assumptions
- `__version__` and `DEFAULT_DB` were not assigned to any listed submodule, so they live in `storage.py` (the version is persisted by `save`, and `DEFAULT_DB` is the default database path) and are re-exported from `__init__.py`; `from inventory import __version__` and `from inventory import DEFAULT_DB` behave exactly as before.
- `__main__.py` was added (not in the listed submodules) because a package needs it for `python -m inventory ...` to keep working.
