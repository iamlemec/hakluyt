# Source text tools

Run `python -m hakluyt.sources` or `voyage-sources` from the repository.
`doctor` lists executables and OCR languages. Search, reading and packets
use only Python.

## Extract text

Prefer a transcription, then embedded PDF text, then OCR. Poppler handles
PDFs. OCR also needs Tesseract and the selected language data.

```sh
python -m hakluyt.sources doctor
python -m hakluyt.sources pdf book.pdf --pages 12-24 --layout -o book.txt
python -m hakluyt.sources ocr scan.pdf --pages 12-24 --language eng -o scan.txt
python -m hakluyt.sources ocr page.png --language por -o page.txt
```

PDF ranges are inclusive from 1. Omit `--pages` for the whole PDF. UTF-8
`=== Page N ===` markers count physical pages (including blanks) or image
frames. Cite printed pages separately. Images accept no page range.

Use `--layout` for tables. OCR defaults to `--dpi 300 --psm 3` and accepts
combined languages like `eng+por`. Check doubtful names, dates and amounts
against the scan. [Tesseract options](https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html)

## Search and read

```sh
python -m hakluyt.sources search book.txt 'Bantam|Banten' --regex --context 3
python -m hakluyt.sources read book.txt --lines 100-180
```

Search defaults to literal, case-insensitive matches within lines. Try
`--case-sensitive`, `--lines` or `--pages` (requires markers). `--limit`
defaults to 20 matching lines or 200 lines for reading. Check `truncated`.
Blank lines and markers count toward line numbers. Editing text can shift them.

## Packets and the optional Codex launcher

```sh
python -m hakluyt.sources packet book.txt --pages 12-24 \
  --reference 'Author, title, edition, volume (year), scan URL' -o task.md
python -m hakluyt.sources agent task.md -o candidates.json --dry-run
```

Select a complete account by pages or lines. Packets include citations,
locators and instructions. Oversized packets fail (`--max-chars 40000`).

Removing `--dry-run` uses the authenticated Codex CLI account for one ephemeral,
read-only run. It saves the reply without importing. For persistent sessions
see [ingestion](INGESTION.md).

Commands print JSON to stdout and diagnostics to stderr. Use `-o` for files
and `--force` to replace existing outputs. Keep inputs separate.
