# SatyPDF

Turn a saved Python notebook into a searchable PDF or an editable Word document. SatyPDF reads cells and saved outputs in order, works offline after installation, and leaves your notebook unchanged. It never runs your cells.

## First export

Use Python 3.11 or later. In a notebook cell, install [SatyPDF from PyPI](https://pypi.org/project/satypdf/) with `%pip install satypdf`. In a terminal, use `python -m pip install satypdf` in the environment your kernel uses.

Save your notebook with the outputs you want. In a separate cell, run

```python
import satypdf

satypdf.export()
```

For a local notebook named `study.ipynb`, this creates `study.pdf` beside it. The call returns a `pathlib.Path`. Choose a new filename for each export. SatyPDF never overwrites a file.

## Choose one export call

| Call | Local result |
| --- | --- |
| `satypdf.export()` | `study.pdf` beside the notebook |
| `satypdf.export("pdf")` | Same default PDF |
| `satypdf.export("docs")` | `study.docx` beside the notebook |
| `satypdf.export("report.pdf")` | `report.pdf` in the working directory |
| `satypdf.export("report.docs")` | `report.docx` in the working directory |
| `satypdf.export("report.docx")` | Same custom Word file |

Custom filenames can include a local folder. Use `"docs"` for the default Word file. Both `.docs` and `.docx` produce a `.docx` file.

## What appears in the document

- The Botanical layout includes highlighted code, Markdown, tables, equations, saved plots and text outputs.
- Both formats skip dedicated export cells. In mixed cells, SatyPDF removes recognized top-level export commands and complete saved confirmations while keeping unrelated code and outputs. Markdown examples, comments and strings remain visible in retained cells.
- Save first. Unsaved changes are unavailable. Interactive charts need a saved static representation. Some TeX expressions and PDF scripts are unsupported.

## Where it works

Use Jupyter Notebook, JupyterLab, VS Code Jupyter or a Python script with a local file. In Google Colab and Kaggle, select a saved notebook copy in the runtime.

[Usage and troubleshooting](https://github.com/satyearth/satypdf/blob/main/docs/USAGE.md) · [Compatibility](https://github.com/satyearth/satypdf/blob/main/docs/COMPATIBILITY.md) · [Tutorial](https://github.com/satyearth/satypdf/blob/main/satypdf.ipynb)

## Botanical showcase

[PDF](https://github.com/satyearth/satypdf/blob/main/examples/botanical-showcase.pdf) | [Word](https://github.com/satyearth/satypdf/blob/main/examples/botanical-showcase.docx)
--- | ---
![PDF preview of the Botanical notebook](https://raw.githubusercontent.com/satyearth/satypdf/main/examples/botanical-showcase.pdf-preview.png) | ![Word preview of the Botanical notebook](https://raw.githubusercontent.com/satyearth/satypdf/main/examples/botanical-showcase.docx-preview.png)

[PyPI version history](https://pypi.org/project/satypdf/#history) · [MIT license](https://github.com/satyearth/satypdf/blob/main/LICENSE) · Developed by [Satya](https://github.com/satyearth)
