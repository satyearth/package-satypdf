# SatyPDF

Turn a saved Python notebook into a searchable PDF or an editable Word document. SatyPDF reads cells and saved outputs in order, works offline after installation, and leaves your notebook unchanged. It never runs your cells or sends telemetry. In hosted environments, review private data before uploading a copy.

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
- Save first. Unsaved changes are unavailable. Interactive charts need a saved static representation. Some TeX expressions and writing systems are unsupported in PDF.

## Jupyter Notebook

1. Open your `.ipynb` in a Python 3.11+ kernel. Run `%pip install satypdf` in a cell. Restart the kernel if prompted.
2. Run the cells whose results you want. Click **Save** and wait for the save to finish.
3. In a new cell, run `import satypdf` followed on the next line by `satypdf.export()` for PDF or `satypdf.export("docs")` for Word.
4. Open the result link or find the file beside the notebook. On a remote server, select it in the Jupyter file browser and choose **Download**.

## JupyterLab

1. Open the notebook from the file browser. Select a Python 3.11+ kernel and run `%pip install satypdf` in a cell.
2. Run the cells you want to include. Choose **File → Save Notebook** with the outputs visible.
3. In a new cell, run `import satypdf`, then `satypdf.export()` for PDF or `satypdf.export("docs")` for Word.
4. Refresh the file browser. The document appears in the notebook folder. Right-click it and choose **Download** to save a local copy.

## VS Code Jupyter

1. Install the Python and Jupyter extensions. Open a local `.ipynb` and use **Select Kernel** to choose Python 3.11 or later.
2. Run `%pip install satypdf` in the notebook. Run your analysis and save the notebook with its outputs using **Ctrl+S** or **Cmd+S**.
3. In a new cell, run `import satypdf`, then `satypdf.export()` for PDF or `satypdf.export("docs")` for Word.
4. Find the document next to the notebook in Explorer. Open it with a PDF reader or Word.

## Google Colab

[Open the SatyPDF tutorial in Colab](https://colab.research.google.com/github/satyearth/package-satypdf/blob/main/satypdf.ipynb)

1. Connect to a Python runtime and run `%pip install satypdf` in a cell.
2. Run your analysis and save the notebook. Make sure outputs are included when saving. Choose **File → Download → Download .ipynb** to download the current notebook with its outputs to your computer.
3. In a new cell in Colab, run

   ```python
   import satypdf
   satypdf.export()
   ```

   For Word, replace the last line with `satypdf.export("docs")`.
4. When the file picker appears, upload the **saved .ipynb you just downloaded**. SatyPDF reads that copy. Download a fresh copy after making changes.
5. Open the **Files** panel on the left and refresh it. Under `/content`, open the three-dot menu beside `notebook.pdf` or `notebook.docx` and choose **Download**. The picker uses the name `notebook.ipynb` regardless of the original filename.

## Kaggle

1. Run `%pip install satypdf` in a Python notebook. Enable Internet for installation if needed.
2. Run your analysis and save a version with outputs. Download the saved `.ipynb` and attach it as a private input, or place a saved copy under `/kaggle/working`.
3. **Interactive session** — Run `import satypdf`, then `satypdf.export()` for PDF or `satypdf.export("docs")` for Word. Enter the number of your file in the list of notebooks under `/kaggle/working` and `/kaggle/input`, even if only one appears.
4. **Batch run** — Instead of using the picker, set the exact input path before exporting. Replace the example path with yours. This also works interactively if there are more than 50 notebooks.

   ```python
   import os
   import satypdf

   os.environ["SATYPDF_NOTEBOOK_PATH"] = "/kaggle/input/my-data/study.ipynb"
   satypdf.export("docs")
   ```

5. Download the file from **Output**. For `study.ipynb`, the default destination is `/kaggle/working/study.pdf` or `/kaggle/working/study.docx`.

## Standalone Python

1. Use a Python 3.11+ environment. In a terminal, run `python -m pip install satypdf`.
2. Save the notebook with outputs in your editor. Open a terminal in its folder. With exactly one `.ipynb` in the working directory, SatyPDF finds it automatically.
3. Save this as `export_study.py` and run `python export_study.py`. For Word, use `satypdf.export("docs")` instead.

   ```python
   import satypdf

   document = satypdf.export()
   print(document.resolve())
   ```

4. If the notebook is elsewhere or several notebooks share the folder, add these lines before the export call. Replace the example with your relative or absolute path.

   ```python
   import os
   os.environ["SATYPDF_NOTEBOOK_PATH"] = "study.ipynb"
   ```

5. Open the printed path. Default files go beside the selected notebook. Relative custom names resolve from the process working directory.

An explicit `SATYPDF_NOTEBOOK_PATH` overrides automatic discovery and hosted pickers. Run `os.environ.pop("SATYPDF_NOTEBOOK_PATH", None)` after importing `os` to clear it in the current process.

## Botanical showcase

[PDF](https://github.com/satyearth/package-satypdf/blob/main/examples/botanical-showcase.pdf) | [Word](https://github.com/satyearth/package-satypdf/blob/main/examples/botanical-showcase.docx)
--- | ---
![PDF preview of the Botanical notebook](https://raw.githubusercontent.com/satyearth/package-satypdf/main/examples/botanical-showcase.pdf-preview.png) | ![Word preview of the Botanical notebook](https://raw.githubusercontent.com/satyearth/package-satypdf/main/examples/botanical-showcase.docx-preview.png)

[PyPI version history](https://pypi.org/project/satypdf/#history) · [MIT license](https://github.com/satyearth/package-satypdf/blob/main/LICENSE) · Developed by [Satya](https://github.com/satyearth)
