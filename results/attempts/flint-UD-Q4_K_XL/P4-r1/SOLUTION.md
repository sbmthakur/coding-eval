# Solution

## Status
done

## What was wrong / what was added
`inventory.py` was a single 208-line module mixing the data model, storage, reports and CLI. It was split into the `inventory/` package with focused submodules (models, storage, reports, cli), a re-exporting `__init__.py`, and a `__main__.py` entry point so `python -m inventory` keeps working. The old `inventory.py` was removed.

## Files changed
- `inventory/models.py` — new: `InventoryError`, `UnknownSku`, `Item`, `Inventory`, plus `__version__` and `DEFAULT_DB`
- `inventory/storage.py` — new: `load`, `save`, `import_csv`, `parse_money`
- `inventory/reports.py` — new: `format_money`, `low_stock`, `valuation_by_location`, `render_table`, `stock_report`
- `inventory/cli.py` — new: `build_parser`, `main`
- `inventory/__init__.py` — new: re-exports all public names including `__version__` and `DEFAULT_DB`
- `inventory/__main__.py` — new: `python -m inventory` entry point (`sys.exit(main())`)
- `inventory.py` — removed

## Tests run
- `python3 -m unittest discover -s tests` — passed (4 tests OK)

## Assumptions
- `__version__` and `DEFAULT_DB` were placed in `models.py` as a single source of truth and re-exported through the package, since both `storage.save` and `cli.build_parser` need them without creating circular imports.
- `python -m inventory` requires `inventory/__main__.py` for a package, which was added to preserve CLI behaviour.
