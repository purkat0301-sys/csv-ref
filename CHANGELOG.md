# Changelog

## 0.1.0 - 2026-12-01

- Check that every foreign key in a child CSV exists in a parent CSV.
- Report orphans, empty keys, duplicate parent keys and unused parent keys. `--strict` turns warnings into a non-zero exit. `--format json`.
- Zero runtime dependencies. Tests and example outputs are checked on Python 3.10-3.13.
