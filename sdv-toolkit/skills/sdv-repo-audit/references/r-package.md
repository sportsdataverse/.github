# R package lenses (cfbfastR, hoopR, wehoop, baseballr, fastRhockey, oddsapiR, cfbplotR, sdvplotR, …)

Make a throwaway copy first and run every R call against it, never against `<W>` or the
main checkout: `git -C <W> archive HEAD | tar -x -C <copy>`. `pkgload::load_all()`
compiles `src/` (C, C++, Fortran) into the tree it loads, and `devtools::document()` /
`pkgdown::build_site()` write, so `Rscript -e 'pkgload::load_all("<copy>", quiet = TRUE); …'`.
Several R installs exist; pick the version the repo's CI uses (`Rscript --version`).

**Safety:** never call stats.nba.com, stats.wnba.com, stats.ncaa.org or Sports Reference
(no live loaders, examples or vignettes that fetch them; `\donttest{}` examples stay
unrun); keep `SDV_PY_LIVE_TESTS`, `SDV_PY_NBA_STATS_LIVE` and the package's own live-test
toggles unset (`NOT_CRAN` unset too, so `skip_on_cran()` tests skip); run tests or
examples only inside `sdv-review-pr`'s `scripts/sandbox.sh` (no network, no secrets) or
not at all; `--frozen` on any uv command a Python helper needs.
General R concerns route to `sdv-r-reviewer`'s upstream skills; this audit owns the
claims, coverage and currency.

## 01 contributor-docs

**Files:** `NEWS.md`, `README.Rmd` + `README.md`, `CONTRIBUTING.md` / `.github/CONTRIBUTING.md`,
`CLAUDE.md`, `AGENTS.md`, `DESCRIPTION`, `cran-comments.md`, `.github/ISSUE_TEMPLATE/*`,
`.github/pull_request_template.md`, `.github/workflows/*.yml`, `_pkgdown.yml`, `vignettes/*.Rmd`.

| Claim kind | How to verify |
|---|---|
| `README.md` rendered from `README.Rmd` | the two agree (a stale knit is the usual drift); a code chunk's output matches the current function |
| Function names, arguments in prose and examples | exported? (`NAMESPACE`); argument exists (`formals(pkg::fn)`) |
| Counts ("N functions", "seasons 2002-2025") | `length(getNamespaceExports("pkg"))`; season floors against the loader's own check |
| `NEWS.md` | top heading `# pkg (development version)` between releases; released headings match CRAN/tags; bullets name the function and the PR/issue |
| `DESCRIPTION` | `Version`, `URL`/`BugReports` resolve, `Depends: R (>= x)` matches CI matrix, `Imports`/`Suggests` used (`grep -rn "pkg::"`) |
| Commands in CONTRIBUTING | `devtools::check()`, `pkgdown::build_site()`, test env vars (`NOT_CRAN`, live toggles) are the ones CI uses |
| Templates | `packageVersion("pkg")` asked for (not a field that does not exist); dropdowns list real sports/functions |
| `cran-comments.md` | current submission, not the last one |
| Contradictions / jargon | same fact twice with two values; internal ids, private repos, local paths |

## 02 companions

Plotting and surface companions: **cfbplotR** (cfbfastR), **nflplotR** (nflfastR family),
**sportyR** (surfaces for every sport), **sdvplotR** (SDV-wide theme/colors); data
companions: the matching `*-data` release repos and `sportsdataverse-py` for parity.

**Files:** `DESCRIPTION` `Suggests`, `vignettes/*`, `_pkgdown.yml` articles + navbar,
`README.Rmd` companion section, roxygen `@seealso`, the companion's sibling checkout.

| Check | How |
|---|---|
| Declared | companion in `Suggests` (not `Imports` unless used at runtime), with a version floor that exists on CRAN |
| Guarded | every use behind `rlang::check_installed()` / `requireNamespace()` |
| Vignette coverage matrix | one row per vignette/article: companion used? plot? coordinates or team colors shown only as a table? |
| Links both directions | this package's site links the companion; the companion's README/site links back and calls functions that exist in this package's **CRAN** version |
| Python parity | the sdv-py twin of each headline function exists and is named consistently (`load_cfb_pbp` ↔ `load_cfb_pbp`) |

## 03 coverage

**Files:** `_pkgdown.yml` (reference index, articles, navbar), `NAMESPACE`, `man/*.Rd`,
`README.Rmd`, `pkgdown/index.md` (if the home page is not the README), `vignettes/`.

| Check | How |
|---|---|
| Reference index complete | `pkgdown::check_pkgdown("<copy>")` (read-only check); exported functions missing from `_pkgdown.yml`, entries naming unexported or removed topics |
| Articles listed | every vignette appears under `articles:`; no dead entry |
| README function tables vs exports | set difference; hard-coded counts (`counts` probe) |
| Naming | section titles consistent with the sibling packages (hoopR ↔ wehoop mirror each other) |
| Dead links | `urlchecker::url_check("<copy>")`, plus a live sample of the site's navbar |
| Old names | renamed/deprecated functions still shown in README or articles (`lifecycle::deprecate_*` calls tell you which) |

## 04 currency

**Files:** `DESCRIPTION`, `NEWS.md`, `renv.lock` (if present), `.github/workflows/*`.

| Area | Commands |
|---|---|
| Release | `release` probe (`--cran <pkg>`); dev version `x.y.z.9000` between releases is normal, so weigh commits since the tag |
| CRAN health | WebFetch `https://cran.r-project.org/web/checks/check_results_<pkg>.html`: any ERROR/WARN flavor, a deadline notice |
| Outdated deps | `Rscript -e 'remotes::dev_package_deps("<copy>")'` (takes a source directory; `package_deps()` takes package names); floors in `DESCRIPTION` far below what CI installs mean the floor is untested |
| Advisories | `osv` probe on `renv.lock` when one exists; otherwise say "no lock, n/a" |
| CI on main | R-CMD-check, test-coverage, pkgdown workflows at the SHA; pkgdown deploys only on push to main, so check its last run and the gh-pages head |
| testthat warnings | every test job (R-CMD-check and test-coverage) at the SHA shows `FAIL 0` and `WARN 0` in its testthat summary; read each log with the commands below the table. `WARN` above 0 or a `── Warning (` line is a finding even when R CMD check is clean; a job with no summary line is unverified, never `WARN 0`. Matrix rows, a covr job without a summary and the fixes: `sdv-r-reviewer` `cran` lens |
| Crons | every `schedule:` workflow's last 5 runs |
| Site freshness | gh-pages head commit vs the SHA; reference page for the newest export exists live |

testthat warnings, for each R-CMD-check and test-coverage run at the SHA:

```bash
repo=$(gh repo view --json nameWithOwner -q .nameWithOwner)   # from the fresh clone
sha=$(git rev-parse HEAD)                                     # the clone is at the pinned SHA
gh run list -R "$repo" -c "$sha" --json databaseId,workflowName,status,conclusion \
  --jq '.[] | select(.workflowName | test("R-CMD-check|test-coverage"))'
run_id=...   # each databaseId from the list above, in turn
gh run view "$run_id" -R "$repo" --log | grep -E 'FAIL [0-9]+ \| WARN [0-9]+|── Warning \('
```

## 05 polish

Rank: GitHub landing → CRAN page → pkgdown home → reference index → a reference page →
articles → news → 404.

| Check | How |
|---|---|
| README header | hex logo, CRAN/lifecycle/R-CMD-check badges resolve and agree; no dev-only install as the first line when it is on CRAN |
| README standard | `python <skill-dir>/scripts/check_r_readme.py --repo-dir "$W" --slug o/r` — sections/order, bold headings, the full badge set with each badge's backing (CRAN, R-universe, workflows), install lines, authors vs DESCRIPTION, `twitter.com`, `/stargazers`, logo alt, Rmd/md parity (`sdv-conventions/references/readme.md`) |
| `DESCRIPTION` Title/Description | title case, no "R package for", the description reads as a sentence; this is the CRAN page |
| Repo About box | `gh repo view o/r --json description,repositoryTopics,homepageUrl` (homepage = pkgdown URL) |
| pkgdown theme | SDV dark on-brand theme, shared CSS, favicon set (`pkgdown/favicon/`), no Bootstrap 5 regressions |
| Leaked internals | `leaks` probe over `man/`, `vignettes/`, `README*`, `NEWS.md`; roxygen comments render, so they count |
| Examples | `\dontrun{}` vs `\donttest{}` used deliberately; examples that error on the live site |
| Root clutter | `.Rbuildignore` covers dev files; tracked scratch (`*.Rproj.user`, `inst/doc` duplicates, data dumps) |
