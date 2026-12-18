import json
from pathlib import Path
from typing import Any

import nbformat
import pytest

from satypdf.errors import NotebookReadError
from satypdf.extraction import (
    EXPORT_CELL_TAG,
    extract_notebook,
    extract_snapshot,
    is_export_only,
)
from satypdf.feedback import notebook_result
from satypdf.hosted import COLAB, KAGGLE


def write_notebook(path: Path, cells: list[dict[str, Any]]) -> None:
    path.write_text(
        json.dumps(
            {
                "cells": cells,
                "metadata": {},
                "nbformat": 4,
                "nbformat_minor": 5,
            }
        ),
        encoding="utf-8",
    )


def test_extraction_preserves_order_saved_outputs_and_export_tag(
    tmp_path: Path,
) -> None:
    notebook_path = tmp_path / "analysis.ipynb"
    stream_output = {"output_type": "stream", "name": "stdout", "text": "saved\n"}
    rich_output = {
        "output_type": "display_data",
        "data": {
            "text/plain": "table",
            "image/png": "cG5n",
            "application/json": {"rows": [1, 2]},
        },
        "metadata": {},
    }
    write_notebook(
        notebook_path,
        [
            {
                "cell_type": "markdown",
                "id": "title",
                "metadata": {},
                "source": "# Title",
            },
            {
                "cell_type": "code",
                "execution_count": 1,
                "id": "saved-code",
                "metadata": {},
                "outputs": [stream_output, rich_output],
                "source": "print('saved')",
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "id": "export-cell",
                "metadata": {"tags": [EXPORT_CELL_TAG]},
                "outputs": [],
                "source": "satypdf.export()",
            },
        ],
    )

    extracted = extract_notebook(notebook_path)

    assert [cell.cell_type for cell in extracted.cells] == ["markdown", "code"]
    assert extracted.cells[1].source == "print('saved')"
    assert extracted.cells[1].outputs == (stream_output, rich_output)


def test_extraction_retains_empty_and_error_outputs(tmp_path: Path) -> None:
    notebook_path = tmp_path / "analysis.ipynb"
    error_output = {
        "output_type": "error",
        "ename": "ValueError",
        "evalue": "saved error",
        "traceback": ["ValueError: saved error"],
    }
    write_notebook(
        notebook_path,
        [
            {
                "cell_type": "code",
                "execution_count": 1,
                "id": "no-output",
                "metadata": {},
                "outputs": [],
                "source": "value = 1",
            },
            {
                "cell_type": "code",
                "execution_count": 2,
                "id": "error",
                "metadata": {},
                "outputs": [error_output],
                "source": "raise ValueError('saved error')",
            },
        ],
    )

    extracted = extract_notebook(notebook_path)

    assert extracted.cells[0].outputs == ()
    assert extracted.cells[1].outputs == (error_output,)


def test_omit_export_cells_and_only_export_statements_in_mixed_cells(tmp_path: Path) -> None:
    path = tmp_path / "survey_v2-final.ipynb"
    cells = [
        nbformat.v4.new_code_cell(
            'import satypdf\nsatypdf.export("docs")',
            outputs=[nbformat.v4.new_output("stream", name="stdout", text="old export")],
        ),
        nbformat.v4.new_code_cell("value = 12\nsatypdf.export()"),
        nbformat.v4.new_markdown_cell("```python\n# This is code, not a title\n```"),
    ]
    nbformat.write(nbformat.v4.new_notebook(cells=cells), path)

    notebook = extract_notebook(path)

    assert notebook.title == "survey_v2-final"
    assert [cell.source for cell in notebook.cells] == ["value = 12", cells[2].source]


@pytest.mark.parametrize("content", ['{"cells":[1],"cells":[],"metadata":{},"nbformat":4,"nbformat_minor":5}', "[]", "null", "{}"])
def test_invalid_notebook_structure_reports_a_read_error(tmp_path: Path, content: str) -> None:
    path = tmp_path / "invalid.ipynb"
    path.write_text(content, encoding="utf-8")

    with pytest.raises(NotebookReadError, match="valid saved notebook"):
        extract_notebook(path)

@pytest.mark.parametrize(
    "source",
    [
        "import satypdf\noutput = satypdf.export()\nprint(output)",
        "output = satypdf.export('report.docs')\nprint(str(output))",
        "print(satypdf.export('pdf'))",
        "result = satypdf.export()\nresult",
        "import satypdf as sp\nsp.export('docs')",
        "from satypdf import export as save\nsave('final.docx')",
        "import satypdf; satypdf.export(); satypdf.export('docs')",
        "display(satypdf.export(\n    'output/my report.pdf',\n))  # saved",
    ],
)
def test_output_path_reporting_is_export_only(source):
    assert is_export_only(source)
    assert not is_export_only(source + "\nprint('published figures')")


@pytest.mark.parametrize("source", [
    "# satypdf.export()",
    'print("satypdf.export()")',
    '"""Example:\nsatypdf.export()\n"""',
    "def example():\n    satypdf.export()",
    "other.export('pdf')",
    "export('docs')",
    "satypdf = other\nsatypdf.export()",
    "import other as satypdf\nsatypdf.export()",
    "satypdf.export('csv')",
    "satypdf.export(filename)",
    "satypdf.export('docs', extra=True)",
    "%%bash\nsatypdf.export()",
    "satypdf.export(",
])
def test_examples_and_uncertain_calls_keep_source_and_outputs(source):
    output = nbformat.v4.new_output("stream", text="Exported a.pdf\n/tmp/a.pdf")
    cell = nbformat.v4.new_code_cell(source, outputs=[output])
    saved = nbformat.v4.new_notebook(cells=[cell])
    (extracted,) = extract_snapshot(Path("example.ipynb"), saved).cells
    assert extracted.source == source
    assert extracted.outputs == (output,)


@pytest.mark.parametrize("platform", ["Jupyter", "VS Code Jupyter", COLAB, KAGGLE])
@pytest.mark.parametrize("mime", [None, "text/plain", "text/html"])
def test_mixed_cell_preserves_unrelated_content(tmp_path, platform, mime):
    target = tmp_path / "A & B.docx"
    result = notebook_result(target, target, platform, tmp_path)
    data = result._repr_mimebundle_(include=[mime] if mime else None)
    status = nbformat.v4.new_output("display_data", data=data)
    keep = [
        nbformat.v4.new_output("stream", text="Exported rows\n"),
        nbformat.v4.new_output("display_data", data={**data, "application/json": {"x": 2}}),
        nbformat.v4.new_output("execute_result", data={"text/plain": "Exported a.pdf\n/tmp/b.pdf"}),
        nbformat.v4.new_output("error", ename="RuntimeError", evalue="saved", traceback=[]),
    ]
    source = (
        "import satypdf\n# satypdf.export()\n"
        "x = 'café'; satypdf.export(\n    'A & B.docs'\n); y = 3\n"
        "p = satypdf.export(); p = x\nprint(p)"
    )
    cell = nbformat.v4.new_code_cell(source, outputs=[keep[0], status, *keep[1:]])
    saved = nbformat.v4.new_notebook(cells=[cell])
    original = nbformat.writes(saved)
    (extracted,) = extract_snapshot(tmp_path / "test.ipynb", saved).cells
    assert extracted.source == "# satypdf.export()\nx = 'café'; y = 3\np = x\nprint(p)"
    assert extracted.outputs == tuple(keep)
    assert nbformat.writes(saved) == original


def test_cross_platform_status_requires_a_complete_match():
    windows = "Exported work.pdf\nC:\\Users\\Student\\work.pdf\n"
    posix = "Exported work.pdf\n/home/student/work.pdf"
    keep = [
        nbformat.v4.new_output("stream", name="stderr", text=windows),
        nbformat.v4.new_output("stream", text=posix + "\nOther content\n"),
        nbformat.v4.new_output("display_data", data={"text/plain": posix, "text/html": "<p>Study</p>"}),
    ]
    cell = nbformat.v4.new_code_cell(
        "import satypdf\nprint(satypdf.__version__); satypdf.export('work.pdf')  # note",
        outputs=[
            nbformat.v4.new_output("stream", text=windows),
            nbformat.v4.new_output("execute_result", data={"text/plain": posix}),
            *keep,
        ],
    )
    saved = nbformat.v4.new_notebook(cells=[cell])
    (extracted,) = extract_snapshot(Path("work.ipynb"), saved).cells
    assert extracted.source == "import satypdf\nprint(satypdf.__version__)  # note"
    assert extracted.outputs == tuple(keep)
