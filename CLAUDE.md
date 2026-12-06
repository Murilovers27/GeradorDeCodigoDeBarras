# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Windows desktop app (PySide6) that fills a Word template with a locally drawn Code 128 barcode and produces warehouse location labels, one per page, singly or in batches. Code, identifiers, UI text, error messages and the README are in Portuguese (pt-BR); keep new ones consistent.

Barcode generation is fully local by design: no external services or API tokens.

## Commands

There is no test suite or linter configured.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

python main.py                          # run the app
pyinstaller GeradorEtiquetasABB.spec    # build dist\GeradorEtiquetasABB.exe
```

Opening and printing go through `os.startfile`, so they need Microsoft Word and a default printer. When testing, replace `os.startfile` so nothing is really printed. The template's footer alignment depends on the Aptos font.

## Architecture

MVC under `app/`, started by `main.py`:

- `models/`: label code sequence, barcode image (drawn with Pillow, using only the bar pattern from `python-barcode`), template rendering (`docxtpl`) and batch merging (`docxcompose`: each label is rendered to a temporary `.docx`, then appended). No Qt imports here.
- `views/`: `janela_principal.py` only builds widgets, exposes getters/setters and emits `*_solicitado` signals. Colors and styling live in `estilo.qss`. Styling `QComboBox` borders in QSS removes the Fusion arrow.
- `controllers/`: validation and flow. Generation (and printing, for "Gerar e imprimir") runs in a daemon `threading.Thread`; it reports back through Qt signals and must not touch widgets.
- `services/impressao.py`: `abrir` / `imprimir`. The user asked for the printing logic to be kept intact.
- `modelo_etiqueta.docx` is an A4 landscape page with `{{ titulo }}`, `{{ codigo_barras }}`, `{{ rotulo }}` and `{{ numero }}`. Each placeholder must stay in a single Word run with uniform formatting.

### Paths when frozen

`app/config.py` resolves paths relative to the project root, or to the executable when frozen. `saida/` goes next to the `.exe`, and a `modelo_etiqueta.docx` placed next to it takes priority over the embedded one. Any new non-Python file read at runtime must be added to `datas` in the `.spec`.

### Code format

`PP-F-CF`: shelf (2 digits), floor, then column letter + floor again, e.g. `01-1-A1`. Shelves 1–3, floors 1–5, columns A–R. `gerar_codigos_lote` orders by column, then floor.

Changing these ranges means touching `gerar_codigos_lote` (including its error messages) and the `PRATELEIRAS` / `COLUNAS` lists beside it. `montar_lote` also parses this format to build the output file name. Manual codes are free-form, but Code 128 accepts only ASCII.

### Output files

If the target `.docx` is open in Word (`PermissionError`), the file is saved again with an `HHMMSS` suffix.

## Known behaviour, pending adjustment

Carried over unchanged from the former tkinter version:

- Generate buttons stay enabled during generation, so a double click can generate and print twice.
- If printing fails in "Gerar e imprimir", the error reads "Erro ao gerar" and "Abrir último" does not point to the created file.
- The preview does not update while typing a manual code.
- "Limpar" empties título, rótulo and número instead of restoring the defaults.
- Typed values are not persisted between runs.
