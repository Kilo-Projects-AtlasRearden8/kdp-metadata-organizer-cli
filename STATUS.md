# STATUS

## What was built

`kdp-meta` — a local Python CLI for organizing KDP book metadata (series, categories, keywords) with safe-by-default dry-run mode. Built for indie authors and small presses (credited to Asdale Dynamics, LLC) who spend hours retyping the same metadata into Amazon KDP for every book.

## Project layout

- `idea.md` — quality-gate idea record (VERDICT: BUILD)
- `pyproject.toml` — project metadata, `kdp-meta` console script entry point
- `src/kdp_meta/` — package: `__init__.py`, `cli.py`, `config.py`, `models.py`, `render.py`, `store.py`
- `tests/test_kdp_meta.py` — 15 unit tests (stdlib `unittest`, runs offline)
- `README.md` — usage with copy-paste commands, credits Asdale Dynamics, LLC
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `.gitignore` — excludes `.venv`, `__pycache__`, `*.egg-info`, `.env`, `.kdp-meta/`
- `STATUS.md` — this file

## Features

- `kdp-meta init` — initialize data dir and config
- `kdp-meta series-add/list/remove` — reusable series templates with categories and keywords
- `kdp-meta book-add/list/remove` — books attached to a series with volume number
- `kdp-meta render` — renders KDP-ready metadata; dry-run by default (nothing submitted)
- `kdp-meta render --execute` / `kdp-meta submit --execute` — submits to a configurable endpoint (stdlib `urllib`)
- Configurable endpoint via `--endpoint` or `kdp-meta config --endpoint <url>`
- Safe by default: dry-run is on unless `--execute` is passed
- No secrets, API keys, or personal data stored; all data lives locally in `~/.kdp-meta/` (or `--dir`)
- MIT licensed, tested, stdlib-only dependencies

## How to run

```bash
cd kdp-metadata-organizer-cli
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
kdp-meta init
kdp-meta series-add "The Massive AI Manual" --categories "Computers & Technology,Artificial Intelligence" --keywords "AI,beginners,machine learning"
kdp-meta book-add "The Massive AI Manual vol. 2" --series "The Massive AI Manual" --volume 2
kdp-meta render "The Massive AI Manual vol. 2"
```

## Verification results

- `pip install -e .` succeeds
- `python -m unittest discover -s tests -v`: 15 tests, OK
- CLI smoke test passed: init, series-add, book-add, render (text + JSON), config all work
- Dry-run mode verified: no network calls unless `--execute` is passed

## Known gaps

- Submission target is a generic JSON endpoint; no Amazon KDP OAuth or real KDP integration (endpoint is user-configurable)
- Single JSON file store; no concurrent-write locking
- No man page or shell completions

## Git

Initialized locally on `main`, commit `ddc0758`. Not pushed, no remote created.
