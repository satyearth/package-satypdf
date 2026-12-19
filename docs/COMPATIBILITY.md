# Compatibility

Python 3.11–3.14 runs in CI on Windows, Linux and macOS. These jobs exercise the package. They do not launch notebook editors.

## Independent verification

| Environment | Evidence |
| --- | --- |
| Jupyter Notebook 7.7.0 and JupyterLab 4.7.0 | Live Windows tests with Python 3.12.10 and IPykernel 7.4.0 verified saved export exclusion and mixed-cell preservation in both formats for 1.0.1. |
| VS Code Jupyter 2025.9.1 | Earlier Windows tests verified local file selection and both formats. Saved feedback tests cover 1.0.1. |
| Colab and Kaggle | Local adapter and saved feedback tests. Hosted sessions were not independently verified. |

Users reported successful exports in both formats across all five frontends before 1.0.1.

## Limits

The kernel cannot reliably read unsaved editor state. Use separate kernels for concurrent notebooks. A matching saved cell ID can help recover a rename, but moved files and shared kernels may require [explicit selection](USAGE.md#export-a-saved-file).

JupyterLite is unsupported. Static charts require a saved representation. MathText supports a subset of TeX. PDF font coverage depends on available fonts and complex script shaping is limited.
