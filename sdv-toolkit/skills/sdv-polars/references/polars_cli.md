# Quick checks with the polars CLI

`polars` (PyPI `polars-cli`, 0.10.0 when this was written) is a single Rust binary that runs Polars SQL
against local files. It needs no Python environment and answers a check in about 0.8 s, against 2.3-2.7 s
for a venv `python -c` one-liner. Use it for an agent's interactive look at a parquet: schema, row counts,
null counts, a group-by across season files.

**Interactive agent checks only.** Its help says the command is unstable ("options and output can change in
any release"), so never call it from CI, a test suite, a pipeline or a committed script. Those keep using
`pl.read_parquet_schema` / `pl.scan_parquet` from the project's own polars.

## Install

- Windows box: `~/.local/bin/polars.exe` (on PATH) is the install and works as installed, so call
  `polars` directly; don't reinstall it.
- Anywhere else: `uvx --from polars-cli polars ...` (uv resolves the tool each call, so about 3.6 s).
- `uv tool install polars-cli` fails on uv 0.11.10 ("No executables are provided by package polars-cli"):
  the exe ships as a wheel data script, which `uv tool install` doesn't link. Don't retry it.
- `uvx` failing with os error 32 (a file in uv's cache is locked by another process): rerun with
  `UV_CACHE_DIR=<your scratch dir>/uvcache UV_LINK_MODE=copy`.

## Recipes

A file is a table: name it by its path in single quotes.

```bash
polars -c "DESCRIBE 'f.parquet'"                                   # column_name, column_type
polars -c "SELECT count(*) n, count(*) - count(team_id) null_team_id FROM 'f.parquet'"
polars -c "SELECT season, count(*) n FROM 'x_*.parquet' GROUP BY season ORDER BY season"  # glob over season files
polars --format csv -c "..."                                       # every row, as csv
polars --read-only -c "..."                                        # refuses statements that write files (COPY ... TO 'x')
```

The default format is `preview`: the first 10 rows and 8 columns, with a row count, and the last statement
runs only as far as the preview needs (up to 10,000 rows), so an error in a later row can stay hidden.
DESCRIBE prints in full. A group-by over more than 10 seasons, or a `SELECT *` on a wide file, needs
`--format csv` (or `--format table`) to show every row and column.

An unknown column fails loudly: the error lists every valid column, and the exit status is 1.

## Release assets: download first

A GitHub release URL fails with HTTP 501 "Unsupported client range", the same failure as polars' own
2.x reader: the release CDN refuses the suffix range request for the footer. Download, then query:

```bash
# one shell call: $D does not survive between calls
D=$(mktemp -d); trap 'rm -rf "$D"' EXIT   # removed even when a step fails (assets can be hundreds of MB)
if command -v cygpath >/dev/null; then D=$(cygpath -m "$D"); fi   # C:/... on Windows: polars doesn't see /tmp
gh release download <tag> -R <owner>/<repo> -p <file>.parquet -D "$D" --clobber   # talks only to GitHub
polars -c "DESCRIBE '$D/<file>.parquet'"
# or, for a URL you already trust: curl -sL -o f.parquet <release_url>
```

`/dev/stdin` is not a path on Windows, so `curl ... | polars -c "... read_parquet('/dev/stdin')"` fails
there; use the temp file.

## The test that goes with it

Each check is only worth its exit status and output, so assert both:

```bash
polars -c "SELECT nope FROM 'f.parquet'" >/dev/null 2>&1; test $? -eq 1   # bad column exits 1

# DESCRIBE's column list equals the python reader's for the same file
polars --format csv -c "DESCRIBE 'f.parquet'" | tail -n +2 | cut -d, -f1 | tr -d '\r' > cli_cols.txt
uv run --no-project --with "polars>=2,<3" python -c \
  "import polars as pl, sys; print('\n'.join(pl.read_parquet_schema(sys.argv[1])))" f.parquet \
  | tr -d '\r' > py_cols.txt
diff cli_cols.txt py_cols.txt
```

Both held on `cfb_ratings_2025.parquet` from the `cfb_ratings` release (18 columns, identical order).
Types print in SQL names (`BIGINT`, `VARCHAR`, `DOUBLE PRECISION`), not polars dtypes: compare names with
DESCRIBE, and dtypes with `pl.read_parquet_schema`.
