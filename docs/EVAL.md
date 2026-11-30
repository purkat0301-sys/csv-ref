# How csv-ref was checked

The check is a set membership test on key columns, recomputed in the unit tests.

- `examples/lines-clean.csv` and `examples/orders-clean.csv` share two order ids. CI requires a clean report.
- `examples/lines.csv` has an orphan `SO-109`, an empty child key, and a parent order `SO-102` that is never used. The unit tests require those three codes, and CI diffs the full output.
- Duplicate parent keys are a warning. `--strict` exits 1 when warnings are present.

This is not a test against a live database. Column names are taken from the file or from `--key` / `--child-key` / `--parent-key`.
