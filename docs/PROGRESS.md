# Maintenance status

## 1.0.1

- [Export filtering](https://github.com/satyearth/satypdf/commit/d4ce0375161b7507eac29c942bda27cb3da140b0) addresses reports of commands and confirmations appearing in exported documents. All six calls use the same extraction step.
- Windows validation covered 137 tests, Ruff, isolated wheel installation, offline export and collision checks. Live checks included PDF inspection and a read-only Word review. See [platform evidence](COMPATIBILITY.md).
- [Published on PyPI](https://pypi.org/project/satypdf/1.0.1/). Verified the version, package metadata and complete README, including all six platform guides. Both downloaded archives matched the final local files and PyPI SHA-256 digests.
- A fresh isolated PyPI installation passed `pip check`. PDF and DOCX exports omitted dedicated export cells, mixed-cell commands and saved confirmations while preserving unrelated code, output and the original notebook. Removed the temporary environment and local distributions after verification.

## Maintenance checks

Run `ruff check .` and `python -m pytest` with the development extras. Use `tests/platform_frontend_smoke.py` for frontend changes. Build from tracked files, verify the wheel in isolation, check dependencies and both archives, and record SHA-256 digests before upload.
