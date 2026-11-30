> **Need to check that every order line still points at an order that exists in the parent file, before you post the invoice? Start here.**
> csv-ref reads a child CSV and a parent CSV, and reports foreign keys that are missing, empty, or unused. It is a local file check, not a database constraint.

<div align="center">

# csv-ref

**Does every foreign key in this CSV exist in the parent file?**

[![CI](https://github.com/purkat0301-sys/csv-ref/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/csv-ref/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/messy.svg" alt="csv-ref reporting an orphan order line, an empty key and an unused parent order" width="900">

<sub>Real output on the fictional files in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

A packing list, invoice extract or line file can still carry an order id that was deleted from the header file, or a blank key that nobody noticed in a long column. csv-ref is a local check of that pair of CSVs.

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/csv-ref

csv-ref lines.csv --parent orders.csv
csv-ref lines.csv --parent orders.csv --key order_id
csv-ref lines.csv --parent orders.csv --child-key order_id --parent-key id
```

If `--key` / `--child-key` / `--parent-key` are omitted, the tool looks for a common alias such as `order_id`, `invoice_id`, `sku` or `id`.

## What it checks

| Code | Meaning |
|---|---|
| `orphan` | The child key is not in the parent file |
| `empty-child-key`, `empty-parent-key` | A key cell is empty |
| `duplicate-parent-key` | Warning: the same parent key appears more than once |
| `unused-parent` | Warning: a parent key is never used in the child file |

Exit codes: `0` clean, `1` errors (or warnings with `--strict`), `2` usage or read error.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/csv-ref
- run: csv-ref lines.csv --parent orders.csv
```

## Limitations

- Only one key column is compared in 0.1.0 (no composite keys).
- This is a value match, not a database foreign-key constraint, and it does not join other columns.
- Tested on made-up files, not on a live ERP extract.

## Compared with other options

Spreadsheet and database tools can check referential integrity inside their own schemas. A GitHub search on 2026-12-01 found no dedicated zero-dependency Python CLI whose job is to check a child CSV against a parent CSV. Related: [csv-map](https://github.com/purkat0301-sys/csv-map), [threeway-csv](https://github.com/purkat0301-sys/threeway-csv), [pack-csv](https://github.com/purkat0301-sys/pack-csv).

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

## License

MIT, see [LICENSE](LICENSE).
