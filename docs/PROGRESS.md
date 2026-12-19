# Maintenance status

## 1.0.1

- [Export filtering](https://github.com/satyearth/satypdf/commit/d4ce0375161b7507eac29c942bda27cb3da140b0) addresses reports of commands and confirmations appearing in exported documents. All six calls use the same extraction step.
- Windows validation covered 137 tests, Ruff, isolated wheel installation, offline export and collision checks. Live checks included PDF inspection and a read-only Word review. See [platform evidence](COMPATIBILITY.md).
- Publication preparation consolidated the guides and tutorial and retained the synthetic showcases. PyPI upload remains a separate manual step.

## Maintenance checks

Run `ruff check .` and `python -m pytest` with the development extras. Use `tests/platform_frontend_smoke.py` for frontend changes. Build from tracked files, verify the wheel in isolation, check dependencies and both archives, and record SHA-256 digests before upload.
