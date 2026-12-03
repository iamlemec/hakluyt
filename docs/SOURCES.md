# Source text tools

Run `python -m hackluyt.sources` from the repository, or use the installed
`voyage-sources` alias. These commands prepare and inspect files. For the API
worker workflow, see [INGESTION.md](/home/doug/mlai/hackluyt/docs/INGESTION.md).

## Dependencies

Python uses the standard library. External tools are needed for conversion:

| Command | Requirements |
| --- | --- |
| `pdf` | Poppler: `pdfinfo`, `pdftotext` |
| `ocr` for PDF | Poppler: `pdfinfo`, `pdftoppm`; Tesseract and selected language data |
| `ocr` for image | Tesseract and selected language data |
| `search`, `read`, `packet` | None |
| `agent` | Installed, authenticated Codex CLI |

`python -m hackluyt.sources doctor` reports executable paths and installed OCR
languages; it does not verify Codex authentication. Package examples:

```sh
# Arch Linux
sudo pacman -S poppler tesseract tesseract-data-eng
# Debian/Ubuntu
sudo apt install poppler-utils tesseract-ocr tesseract-ocr-eng
```

## Extract text

Prefer a transcription or embedded PDF text before OCR. Example input paths below
are placeholders.

```sh
python -m hackluyt.sources pdf /path/to/book.pdf -o /tmp/book.txt
python -m hackluyt.sources pdf /path/to/book.pdf --pages 12-24 --layout -o /tmp/tables.txt
python -m hackluyt.sources ocr /path/to/scan.pdf --pages 12-24 --language eng -o /tmp/scan.txt
python -m hackluyt.sources ocr /path/to/page.png --language por -o /tmp/page.txt
```

`--pages` selects inclusive physical PDF pages starting at 1; omit it for the
whole PDF. Output is UTF-8 with `=== Page N ===` markers, including blank pages.
These are **physical pages, not printed page numbers**. Image OCR numbers
images/frames from 1 and does not support page selection.

`--layout` preserves spacing for tables. OCR defaults to 300 DPI and Tesseract
segmentation mode 3; `--dpi` and `--psm` override them. Combine installed languages
with codes such as `eng+por`. Check doubtful names, dates, and amounts against the
scan. OCR does not reliably recognize handwriting or create a searchable PDF.
[Tesseract options](https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html).

## Search and read

```sh
python -m hackluyt.sources search /tmp/book.txt "Bantam" --context 3 --limit 10
python -m hackluyt.sources search /tmp/book.txt 'Bantam|Banten' --regex --pages 12-24
python -m hackluyt.sources read /tmp/book.txt --lines 100-180
```

Search is literal and case-insensitive by default. `--regex` and `--case-sensitive`
change matching; `--pages` or `--lines` narrows the range. Matches stay within
individual lines, so try shorter terms or spelling variants for broken words.
Results include source lines, context, and a `truncated` flag. Defaults are 20
matching lines for search and 200 lines for read; adjust `--limit` as needed.

Line numbers include blank lines and page markers. Plain transcriptions have null
page values; page selection requires the tool's markers. Editing working text
changes line locators. Use verified printed pages/folios in citations when available.

## Packets and the optional Codex launcher

Select a complete account or related passage, keeping its citation:

```sh
python -m hackluyt.sources packet /tmp/book.txt --pages 12-24 \
  --reference 'Author, Title, editor, edition, volume (year), scan URL' \
  -o /tmp/account-task.md
```

Either `--pages` or `--lines` is required. The prompt contains text, locators, and
extraction instructions requesting a candidate JSON array. Its default ceiling is
40,000 characters; oversized selections fail. `--max-chars` adjusts that limit.

For an independent one-shot Codex run:

```sh
python -m hackluyt.sources agent /tmp/account-task.md -o /tmp/candidates.json --dry-run
```

Omitting `--dry-run` incurs the configured Codex account's usage. This runs
`codex exec` with a read-only sandbox and ephemeral session, saving its final
response verbatim. It has no continuation or import step. Use the API runner in
[INGESTION.md](/home/doug/mlai/hackluyt/docs/INGESTION.md) for persistent workers.

## Output conventions

Commands print JSON results to stdout and diagnostics to stderr. Text, packets,
and responses go to `--output` files after successful processing. Existing files
require `--force`; inputs cannot also be outputs. Dry runs and dependency probes
do not establish that a conversion or model call will succeed.
