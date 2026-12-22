# Maintenance status

## Repository migration (2026-12-23)

- GitHub moved to [satyearth/package-satypdf](https://github.com/satyearth/package-satypdf). The PyPI project, import and export calls remain unchanged.
- [CVE-2026-137940](https://github.com/python-pillow/Pillow/security/advisories/GHSA-rr9w-vmjp-9cg9) remains open in Pillow 13.0.0. Integer division or modulo on signed image data in `ImageMath` can crash the process. SatyPDF decodes and converts saved images without using those operations. The advisory names 13.1.0 as the fix. Recheck compatibility when that version is available on [PyPI](https://pypi.org/project/pillow/).
- Development only: [CVE-2026-150312](https://github.com/py-pdf/pypdf/security/advisories/GHSA-vxwm-8m4v-3m2w) affects the PDF reader used in tests. Reading character maps in untrusted PDFs can exhaust memory. Tests read locally generated PDFs. The fix requires pypdf 7.2.0 or later, outside the current 6.x range.

## 1.0.1

- [Export filtering](https://github.com/satyearth/package-satypdf/commit/d4ce0375161b7507eac29c942bda27cb3da140b0) addresses reports of commands and confirmations appearing in exported documents. All six calls use the same extraction step.
- Windows validation covered 137 tests, Ruff, isolated wheel installation, offline export and collision checks. Live checks included PDF inspection and a read-only Word review. See [platform evidence](COMPATIBILITY.md).
- [Published on PyPI](https://pypi.org/project/satypdf/1.0.1/). Verified the version, package metadata and complete README, including all six platform guides. Both downloaded archives matched the final local files and PyPI SHA-256 digests.
- A fresh isolated PyPI installation passed `pip check`. PDF and DOCX exports omitted dedicated export cells, mixed-cell commands and saved confirmations while preserving unrelated code, output and the original notebook. Removed the temporary environment and local distributions after verification.

## Maintenance checks

Run `ruff check .` and `python -m pytest` with the development extras. Use `tests/platform_frontend_smoke.py` for frontend changes. Build from tracked files, verify the wheel in isolation, check dependencies and both archives, and record SHA-256 digests before upload.
