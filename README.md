# python_automations

A simple utility to search for target strings across all files in a given directory.

## Key Features
- Search for multiple strings in a single run.
- Limit scanning to specific file extensions (`--ext`).
- Support case-insensitive matching (`--ignore-case`).
- Optionally include hidden files/directories (`--include-hidden`).
- Output as human-readable text or JSON (`--json`).
- Report the number of matches found per file.

## Usage

### Interactive mode (backward-compatible behavior)
```bash
python search_script.py
```

### Command-line mode
```bash
python search_script.py /path/to/project --strings TODO FIXME --ext .py .md
```

### JSON output example
```bash
python search_script.py /path/to/project --strings secret token --json
```

### Which term gets counted?

Suppose `sample/notes.txt` contains `TODO FIXME TODO`. The first matching
term in the argument list determines the count, even if another term
appears earlier in the file.

| Command | Result for `notes.txt` |
| --- | --- |
| `python search_script.py sample --strings TODO FIXME` | One result for `TODO` with 2 matches |
| `python search_script.py sample --strings FIXME TODO` | One result for `FIXME` with 1 match |

Run a separate search for each term if you need both counts.

## Assumptions and Limitations
- Files are read using UTF-8 encoding.
- Binary files or files without read permissions are skipped.
- Each file appears at most once per search. See [Which term gets counted?](#which-term-gets-counted).
