# Security and privacy

- Export uses the saved file in the current runtime. It never runs notebook code, calls notebook servers, reads server credentials or sends telemetry. Colab and Kaggle selection happens inside the hosted runtime. Review private data before uploading a notebook.
- The reader rejects duplicate JSON keys, checks for changes during reads and limits notebooks to 256 MiB. Filesystem timestamps cannot detect every concurrent edit.
- Markdown disables raw HTML. Saved HTML is parsed as static content. SVG processing blocks executable content and external resources. Raster decoders follow the declared MIME type. Size limits cover images, expanded table grids and equations.
- Unsupported content produces diagnostics. Review exported text and image metadata before sharing. Even when a confirmation is omitted from the document, its absolute path may remain in the original notebook.
- Local destinations reject network shares and existing files. Exclusive creation protects against concurrent writers. A forced shutdown during the fallback copy may leave a partial file.

## Maintenance

Review dependency advisories, especially for image and XML processing. Test in isolated environments. Inspect archive contents, bundled licenses and synthetic examples before distribution. Keep local paths, credentials, session logs and application profiles out of packages.
