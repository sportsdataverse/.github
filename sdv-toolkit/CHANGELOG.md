# Changelog

- 0.29.2: `ci_wait.py` (`sdv-ship`) and `pr_context.py` (`sdv-review-pr`) decode `gh`/`git` output as UTF-8 with `errors="replace"`, not the locale default; on Windows (cp1252) a 0x9d byte in a PR body killed the reader and ended in `VERDICT: error`. `ci_wait.py` also writes bot thread text to a cp1252 console with `backslashreplace`, so an emoji no longer raises `UnicodeEncodeError`; the `block_shared_stash` and router hooks decode git output as UTF-8, and `tools/release.py` runs its `render`/`check` children with UTF-8 pipes.
- 0.29.1: testthat `WARN > 0` in any CI test job is a finding (`sdv-r-reviewer` `cran` lens, `sdv-repo-audit` currency, `sdv-review-pr` R-17, `sdv-r-coverage`, `sdv-port`).
