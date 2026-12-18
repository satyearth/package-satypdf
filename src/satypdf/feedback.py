"""Present an export result through the notebook's normal display hook."""

import re
from html import escape, unescape
from pathlib import Path, PurePosixPath, PureWindowsPath
from urllib.parse import quote

from satypdf.hosted import COLAB, KAGGLE

_HINTS = {
    COLAB: "Download it from the Colab Files pane.",
    KAGGLE: "Download it from the Kaggle Output file pane.",
}


def is_export_feedback(output: dict) -> bool:
    """Recognize only complete SatyPDF results in cells with a known export."""
    if output["output_type"] == "stream" and output["name"] == "stdout":
        data = {"text/plain": output["text"]}
    elif output["output_type"] in {"execute_result", "display_data"}:
        data = output["data"]
    else:
        return False
    if not data or data.keys() - {"text/plain", "text/html"}:
        return False

    plain = data.get("text/plain")
    if "text/html" in data:
        match = re.fullmatch(
            r'<div><strong>Exported</strong> '
            r'(?:<a href="\./[^"]+" target="_blank" rel="noopener noreferrer">([^<]+)</a>|([^<]+))'
            r'<br><code>([^<]+)</code>(?:<br>([^<]+))?</div>',
            data["text/html"].strip(),
        )
        if not match:
            return False
        link, label, path, hint = match.groups()
        rendered = f"Exported {unescape(link or label)}\n{unescape(path)}"
        if hint:
            rendered += "\n" + hint
        if plain is not None and plain.rstrip("\r\n") != rendered:
            return False
        plain = rendered

    lines = plain.splitlines()
    if len(lines) == 3 and lines[-1] in _HINTS.values():
        lines.pop()
    if len(lines) != 2:
        return False
    # A notebook saved on another OS can contain either style of absolute path.
    path = PurePosixPath(lines[1]) if lines[1].startswith("/") else PureWindowsPath(lines[1])
    return (
        path.is_absolute() and path.suffix in {".pdf", ".docx"}
        and lines[0] == f"Exported {path.name}"
    )


class ExportedPath(type(Path())):
    """A filesystem path with a rich display for a completed export."""

    def _repr_mimebundle_(self, include=None, exclude=None):
        info = getattr(self, "_export_info", None)
        if info is None:
            return {}
        absolute, link_from, platform = info
        hint = _HINTS.get(platform, "")
        label = escape(self.name)
        if link_from is not None and absolute.is_relative_to(link_from):
            href = quote(absolute.relative_to(link_from).as_posix())
            label = f'<a href="./{href}" target="_blank" rel="noopener noreferrer">{label}</a>'
        plain = f"Exported {self.name}\n{absolute}"
        html = f"<div><strong>Exported</strong> {label}<br><code>{escape(str(absolute))}</code>"
        if hint:
            plain += "\n" + hint
            html += f"<br>{hint}"
        return {
            mime: value
            for mime, value in {"text/plain": plain, "text/html": html + "</div>"}.items()
            if (include is None or mime in include) and (exclude is None or mime not in exclude)
        }


def notebook_result(
    path: Path, absolute: Path, platform: str | None, link_from: Path | None,
) -> Path:
    if platform is None:
        return path
    result = ExportedPath(path)
    jupyter_folder = link_from if platform == "Jupyter" else None
    result._export_info = absolute, jupyter_folder, platform
    return result
