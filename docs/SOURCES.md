# Working with source texts

Run `python -m hackluyt.sources` from the repository, or install the package to get `voyage-sources`. This is a small set of file-processing commands; the voyage database keeps its existing schema and CLI. The first acquisition priority is early long-distance, destination-based voyages, particularly Europe–Asia trade and exploration. Whaling can wait.

## Dependencies

The Python code uses only the standard library. External programs do the document work:

| Command | External requirements |
| --- | --- |
| `pdf` | Poppler: `pdfinfo`, `pdftotext` |
| `ocr` for PDF | Poppler: `pdfinfo`, `pdftoppm`; Tesseract plus the selected language data |
| `ocr` for image | Tesseract plus the selected language data |
| `search`, `read`, `packet` | None |
| `agent` | An installed, authenticated/configured Codex CLI |

```sh
python -m hackluyt.sources doctor
```

`doctor` reports executable paths (null means missing) and installed OCR languages when Tesseract is available. It does not check Codex authentication. Install system packages as needed. On Arch Linux: `sudo pacman -S poppler tesseract tesseract-data-eng`. On Debian/Ubuntu: `sudo apt install poppler-utils tesseract-ocr tesseract-ocr-eng`. Other languages need their corresponding packages.

## Extract once, inspect, then search

Prefer an existing transcription or a PDF's embedded text before OCR. All examples below use placeholder input paths. Working files can live wherever convenient; nothing requires a source registry or manifest.

```sh
python -m hackluyt.sources pdf /path/to/book.pdf -o /tmp/book.txt
python -m hackluyt.sources pdf /path/to/book.pdf --pages 12-24 --layout -o /tmp/tables.txt
python -m hackluyt.sources ocr /path/to/scanned-book.pdf --pages 12-24 --language eng --dpi 300 -o /tmp/scan.txt
python -m hackluyt.sources ocr /path/to/page.png --language por -o /tmp/page.txt
```

`--pages` is a single physical page number or inclusive range, starting at 1. Omit it to process the entire PDF. PDF outputs contain markers such as `=== Page 12 ===`, even when extraction starts partway through the book. These are **physical PDF page numbers**, not printed page or folio numbers. Blank pages are retained and reported in the command summary. Image OCR numbers images/frames from 1. For image input, page selection is not supported.

The output is ordinary UTF-8 text. `--layout` preserves spacing that can help with tables; normal extraction is usually easier to read as prose. OCR renders PDF pages one at a time and removes its temporary images. `--psm` selects a Tesseract segmentation mode, with 3 (automatic) as the default; 6 can help with a single uniform text block. Multilingual OCR uses codes such as `--language eng+por`. See the [Tesseract command-line guide](https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html).

OCR is a reading aid. Check names, dates, amounts, marginal notes, and doubtful passages against the scan. An existing but poor PDF text layer can also need OCR. This command does not recognize handwriting reliably, repair layouts, or create a searchable PDF.

```sh
python -m hackluyt.sources search /tmp/book.txt "Bantam" --context 3 --limit 10
python -m hackluyt.sources search /tmp/book.txt 'Bantam|Banten' --regex --pages 12-24
python -m hackluyt.sources read /tmp/book.txt --pages 15-17
python -m hackluyt.sources read /path/to/transcription.txt --lines 100-180
```

Search is literal and Unicode case-insensitive by default; use `--regex` or `--case-sensitive` when useful. Each match is a line, with its text-file line number, physical page when marked, and nearby lines. Matches do not cross line breaks; try shorter terms or spelling variants where OCR or hyphenation interferes. `--limit` defaults to 20 matching lines, and `truncated` indicates more matches. Use `--pages` or `--lines` to narrow the search.

`read` returns at most 200 lines by default and reports truncation; raise `--limit` or choose a smaller section. All line numbers refer to the actual working text file, including page-marker and blank lines. Plain transcriptions without our markers have null page values; use their printed headings or text-file line numbers as locators. Page selection requires our markers, not form feeds from other extraction tools. Editing the text can change line numbers; use the original book's citation and printed page/folio whenever verified.

## Bounded agent work

First use the contents, index, and search results to find a complete voyage account. Assign an account or a small related group to a worker, with enough surrounding text to understand its beginning and end. Arbitrary equal-sized chunks can split a voyage across workers. If an account is too long, use named sections with a little overlap and reconcile the repeated mentions afterward.

Create a prompt containing the selected text, field names, citation, and extraction conventions:

```sh
python -m hackluyt.sources packet /tmp/book.txt --pages 12-24 \
  --reference 'Author, Title, editor, edition, volume (year), scan URL' \
  -o /tmp/account-task.md
```

Either `--pages` or `--lines` is required. The entire prompt must fit within 40,000 characters by default; oversized selections fail rather than silently losing text. `--max-chars` changes that ceiling. This is a character limit, not a tokenizer. The resulting Markdown file can be read by a sub-agent in the current conversation or passed to any suitable agent manually. It requests a JSON array of candidate voyage objects, without IDs, using ordinary citations and null/omitted unknowns.

The optional launcher starts one independent `codex exec` process and waits for its final response:

```sh
python -m hackluyt.sources agent /tmp/account-task.md -o /tmp/candidates.json --dry-run
python -m hackluyt.sources agent /tmp/account-task.md -o /tmp/candidates.json
```

Run from the repository so its guidance is available. `--dry-run` shows the invocation and does not contact a model. A real run uses the configured Codex model/account, incurs its usual usage, requests the read-only shell sandbox, and runs with ephemeral session storage. The launcher supplies the prompt on stdin and saves the final response; progress goes to stderr. The response is saved verbatim: JSON is requested, but validity and historical accuracy still need review. See [Codex non-interactive mode](https://developers.openai.com/codex/noninteractive/).

This launcher is separate from the parent conversation's native sub-agent tools. It has no queue, automatic subdivision, or database-import step. For parallel work, use distinct prompt/output files and separate workers. A coordinator should keep a short coverage list, reconcile accounts of the same voyage, and check the candidate rows against the cited text before using the existing database `create`/`set` commands. Search the catalogue for ship, captain, dates, and route before adding a row; a repeated ship name is not enough to decide identity. The database `create` command takes one JSON object, not the whole candidate array.

## Suggested first trial

1. Choose a small set of early Netherlands–Asia voyages, provisionally departures in 1595–1620, from [Dutch-Asiatic Shipping](https://www.huygens.knaw.nl/en/resources/dutch-asiatic-shipping-in-the-17th-and-18th-centuries-2/). The resource covers 1595–1795, including predecessors of the VOC. Verify retrieval and reuse terms before importing; a structured export needs its own small mapping into our fields, not OCR.
2. Choose a complete early English East India voyage account to exercise narrative extraction. The [QDL finding aid](https://qdl.qa/en/finding-aid-iorlmar-marine-department-records-1600-c-1879) provides an archival starting point; an existing edited transcription is preferable to handwritten scans for the first trial.
3. Extract a few accounts, give each worker a bounded prompt, and inspect the first candidate records before expanding. Review voyage boundaries, actual versus intended ports, dates, captain/master distinctions, citations, and duplicate accounts.
4. Enter accepted records with the existing database tools. Keep brief notes on which source sections are finished and which need further reading. The current tools prepare evidence and drafts; they do not imply that any historical rows have been acquired.

## Output conventions

Commands print JSON summaries or results to stdout. Extracted text, prompts, and agent responses go to the required `--output` file. Output is only saved after successful processing. Existing files require `--force`; input files cannot be used as outputs. Runtime errors are JSON on stderr with exit status 1; argparse usage errors use status 2. Tool diagnostics and progress also go to stderr. Interrupts return status 130. `doctor` and `agent --dry-run` are informational and do not establish that an OCR engine or model call works end to end.
