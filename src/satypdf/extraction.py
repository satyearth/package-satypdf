"""Validated, non-executing extraction of saved notebook contents."""

import ast
import os
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath
from typing import Any

import nbformat

from satypdf.arguments import EXPORT_SUFFIXES, FORMAT_NAMES
from satypdf.design.markdown import parse_markdown, title_text
from satypdf.errors import NotebookReadError
from satypdf.feedback import is_export_feedback

EXPORT_CELL_TAG = "satypdf-export"
MAX_NOTEBOOK_BYTES = 256 * 1024 * 1024


@dataclass(frozen=True)
class NotebookCell:
    """A notebook cell and its saved outputs, retained in source order."""

    cell_type: str
    source: str
    execution_count: int | None
    outputs: tuple[dict[str, Any], ...]
    tags: tuple[str, ...]
    attachments: dict[str, dict[str, Any]]


@dataclass(frozen=True)
class ExtractedNotebook:
    """Saved notebook data needed by document renderers."""

    path: Path
    cells: tuple[NotebookCell, ...]
    language: str
    title: str | None = None


def extract_notebook(path: str | Path) -> ExtractedNotebook:
    """Read and validate a notebook without executing any of its cells."""
    notebook_path = Path(path).expanduser()
    resolved_path, notebook = read_saved_notebook(notebook_path)
    return extract_snapshot(resolved_path, notebook)


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key in saved notebook.")
        result[key] = value
    return result


def read_saved_notebook(notebook_path: Path) -> tuple[Path, nbformat.NotebookNode]:
    try:
        resolved_path = notebook_path.resolve(strict=True)
        with resolved_path.open("rb") as source:
            before = os.fstat(source.fileno())
            size = before.st_size
            if size > MAX_NOTEBOOK_BYTES:
                raise NotebookReadError(f"Saved notebook exceeds 256 MiB: {notebook_path}.")
            payload = source.read(min(size + 1, MAX_NOTEBOOK_BYTES))
            after = os.fstat(source.fileno())
            if len(payload) != size or after.st_size != size or after.st_mtime_ns != before.st_mtime_ns:
                raise NotebookReadError(f"Saved notebook changed while reading: {notebook_path}.")
        notebook = nbformat.reads(payload.decode("utf-8-sig"), as_version=4, object_pairs_hook=_unique_keys)
        nbformat.validate(notebook)
    except (
        AttributeError,
        OSError,
        RecursionError,
        TypeError,
        UnicodeError,
        ValueError,
        nbformat.validator.ValidationError,
    ) as exc:
        raise NotebookReadError(
            f"Could not read a valid saved notebook at {notebook_path}. "
            "Check the file and save it again in your notebook editor."
        ) from exc
    return resolved_path, notebook


def extract_snapshot(resolved_path: Path, notebook: nbformat.NotebookNode) -> ExtractedNotebook:
    """Extract the same snapshot that was checked by notebook discovery."""
    cells: list[NotebookCell] = []
    for cell in notebook.cells:
        tags = tuple(cell.get("metadata", {}).get("tags", ()))
        if EXPORT_CELL_TAG in tags:
            continue
        source = cell.source
        outputs = cell.get("outputs", ())
        if cell.cell_type == "code":
            source = _without_exports(source)
            if source is None:
                continue
            if source != cell.source:
                outputs = [output for output in outputs if not is_export_feedback(output)]
        cells.append(
            NotebookCell(
                cell_type=cell.cell_type,
                source=source,
                execution_count=cell.get("execution_count"),
                outputs=tuple(deepcopy(dict(output)) for output in outputs),
                tags=tags,
                attachments=deepcopy(dict(cell.get("attachments", {}))),
            )
        )

    metadata = notebook.metadata
    language = (
        metadata.get("language_info", {}).get("name")
        or metadata.get("kernelspec", {}).get("language")
        or "python"
    )
    title = metadata.get("title")
    if not isinstance(title, str) or not title.strip():
        title = next(
            (
                title_text(str(block.content), block.references)
                for cell in cells
                if cell.cell_type == "markdown"
                for block in parse_markdown(cell.source)
                if block.kind == "heading" and block.level == 1 and block.indent == 0
            ),
            None,
        )
    if not title:
        title = resolved_path.stem
    return ExtractedNotebook(
        path=resolved_path,
        cells=tuple(cells),
        language=str(language),
        title=title.strip(),
    )


def is_export_only(source: str) -> bool:
    return _without_exports(source) is None


def _without_exports(source: str) -> str | None:
    """Return original or trimmed source, or None for a dedicated export cell."""
    if "satypdf" not in source:
        return source
    try:
        statements = ast.parse(source).body
    except (SyntaxError, ValueError, RecursionError):
        return source

    bindings = {"satypdf": "module"}
    imports: dict[ast.stmt, str] = {}
    omit: set[ast.stmt] = set()
    used: set[str] = set()
    for stmt in statements:
        match stmt:
            case ast.Import(names=[ast.alias(name="satypdf", asname=alias)]):
                name = alias or "satypdf"
                bindings[name] = "module"
                imports[stmt] = name
                continue
            case ast.ImportFrom(
                module="satypdf", level=0, names=[ast.alias(name="export", asname=alias)]
            ):
                name = alias or "export"
                bindings[name] = "function"
                imports[stmt] = name
                continue
            case ast.Assign(
                targets=[ast.Name(id=name)], value=value
            ) if _export_call(value, bindings):
                bindings[name] = "result"
                omit.add(stmt)
                continue
            case ast.Expr(value=value) if _export_expression(value, bindings):
                omit.add(stmt)
                continue

        # Retain imports used elsewhere and stop tracking reassigned names.
        for node in ast.walk(stmt):
            if isinstance(node, ast.Name):
                used.add(node.id)
                if isinstance(node.ctx, (ast.Store, ast.Del)):
                    bindings.pop(node.id, None)
            elif isinstance(node, ast.alias):
                bindings.pop(node.asname or node.name.split(".")[0], None)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                bindings.pop(node.name, None)

    if not omit:
        return source
    omit.update(stmt for stmt, name in imports.items() if name not in used)
    if len(omit) == len(statements):
        return None
    return _remove_statements(source, statements, omit)


def _remove_statements(source: str, statements: list[ast.stmt], omit: set[ast.stmt]) -> str:
    # AST columns count UTF-8 bytes. Splice the original so comments, quoting,
    # and unrelated statements on the same line survive unchanged.
    lines = source.encode().splitlines(keepends=True)
    for stmt in reversed(statements):
        if stmt not in omit:
            continue
        start, end = stmt.lineno - 1, stmt.end_lineno - 1
        before = lines[start][:stmt.col_offset]
        after = lines[end][stmt.end_col_offset:].lstrip(b" \t;")
        if not after.strip() or after.startswith(b"#"):
            before = before.rstrip(b" \t;")
            if not before and not after.strip():
                after = b""
            elif before and after.startswith(b"#"):
                after = b"  " + after
        lines[start] = before + after
        for line in range(start + 1, end + 1):
            lines[line] = b""
    return b"".join(lines).decode().rstrip("\r\n")


def _export_expression(value: ast.expr, bindings: dict[str, str]) -> bool:
    match value:
        case ast.Call(func=ast.Name(id="print" | "display"), args=[arg], keywords=[]):
            value = arg
            match arg:
                case ast.Call(func=ast.Name(id="str"), args=[inner], keywords=[]):
                    value = inner
    if isinstance(value, ast.Name):
        return bindings.get(value.id) == "result"
    return _export_call(value, bindings)


def _export_call(call: ast.expr, bindings: dict[str, str]) -> bool:
    if not isinstance(call, ast.Call) or call.keywords:
        return False
    match call.func:
        case ast.Name(id=name):
            recognized = bindings.get(name) == "function"
        case ast.Attribute(value=ast.Name(id=name), attr="export"):
            recognized = bindings.get(name) == "module"
        case _:
            return False
    if not recognized or not call.args:
        return recognized
    match call.args:
        case [ast.Constant(value=str(destination))]:
            return (
                destination.lower() in FORMAT_NAMES
                or PureWindowsPath(destination).suffix.lower() in EXPORT_SUFFIXES
            )
        case _:
            return False

