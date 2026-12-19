# Using SatyPDF

## Install

Use a dedicated Python 3.11+ environment. In a notebook, run `%pip install satypdf` and restart the kernel if needed. In a terminal, run `python -m pip install satypdf`. Select that same environment in your editor. If another package requires an older Pillow, use a separate environment for SatyPDF.

## Export a saved file

In Jupyter Notebook, JupyterLab or VS Code Jupyter, save the notebook with its outputs. Use a dedicated kernel and run this in a separate cell.

```python
import satypdf

satypdf.export("docs")
```

A bare call displays a confirmation in supported notebook frontends. Assign the result to a variable to keep it quiet. See [all six calls](../README.md#choose-one-export-call) for naming rules.

- **Colab** — Download the notebook with outputs as an `.ipynb`. Run the export and select that copy when prompted. Retrieve the file from the Files pane. The picker uses `/content/notebook.pdf` or `/content/notebook.docx` by default.
- **Kaggle** — Attach the saved notebook as private input. In an interactive session, select its number when prompted. Look in `/kaggle/working` for the default export. In batch mode, set the path explicitly.
- **Python scripts** — Run from a directory containing one notebook, or set the path as below. Replace the example filename with your own.

```python
import os
import satypdf

os.environ["SATYPDF_NOTEBOOK_PATH"] = "study.ipynb"
document = satypdf.export("reports/study.pdf")
print(document.resolve())
```

The setting takes precedence over automatic discovery for the rest of the process. Remove it with `os.environ.pop("SATYPDF_NOTEBOOK_PATH", None)` to restore automatic selection.

## What appears in the document

SatyPDF skips dedicated export cells and their outputs. In mixed cells it removes recognized standalone exports and complete confirmations. For example, a calculation before an export and its saved result stay together. Calls inside functions, variable destinations and cells that Python cannot parse may remain visible. The `satypdf-export` cell tag excludes the entire cell and its outputs.

## Troubleshooting

| Symptom | What to do |
| --- | --- |
| File already exists | Choose a new filename. Check whether two calls resolve to the same path. |
| Missing or ambiguous notebook | Save the file, check the kernel and explicitly select the local path if needed. |
| Stale output warning | Save the latest outputs and export to a fresh destination. |
| Unsupported output | Check the reported cell and output. Save a static image or table for interactive content. |
| Missing PDF glyphs | Try DOCX with a suitable font installed in your reader. |
