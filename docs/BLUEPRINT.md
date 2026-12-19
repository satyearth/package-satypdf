# SatyPDF architecture

The public entry point is `satypdf.export`. See the [call and filename contract](../README.md#choose-one-export-call). Python 3.11+ source lives in `src/satypdf`.

## From notebook to document

1. `api.py` coordinates one export. `detection.py` selects the saved file using an explicit path, local kernel hints from `notebook_context.py` or standalone directory discovery. `hosted.py` handles Colab and Kaggle selection.
2. `arguments.py` normalizes the format and destination. `errors.py` defines diagnostics. Existing destinations fail before rendering.
3. `extraction.py` validates the saved snapshot with nbformat. It skips tagged and dedicated export cells. For mixed Python cells it uses top-level AST statements and UTF-8 offsets to splice the original source. `feedback.py` formats notebook results and recognizes complete confirmations. Other MIME bundles stay in order.
4. `design/` handles Markdown, static HTML, MIME selection, syntax highlighting, math and images. Botanical tokens and bundled fonts are shared. Keep font attribution and licenses in `fonts/`.
5. `render/pdf.py` uses ReportLab with glyph handling in `pdf_text.py`. `render/docx.py` uses python-docx, embedded fonts and native Office Math where supported. Both can use local MathText rendering.
6. `publication.py` publishes the staged file using a Windows no-replace rename, a POSIX hard link or exclusive creation.

See [security](SECURITY.md) for input and publication boundaries and [compatibility](COMPATIBILITY.md) for platform evidence.
