# kdp-meta

A local, tested CLI for organizing KDP book metadata (series, categories, keywords) with safe-by-default dry-run mode. Built for indie authors and small presses who spend hours retyping the same metadata into Amazon KDP for every book. Credit: Asdale Dynamics, LLC.

## Problem

Self-published authors re-enter series names, categories, and keywords by hand for every book, often copy/pasting between a spreadsheet and Amazon's KDP dashboard. That costs hours per book and invites typos and inconsistent series data across volumes.

## Usage

Install from source:

```bash
cd kdp-metadata-organizer-cli
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Initialize the data directory (creates `~/.kdp-meta` by default):

```bash
kdp-meta init
```

Add a series with reusable categories and keywords:

```bash
kdp-meta series add "The Massive AI Manual" \
  --categories "Computers & Technology,Artificial Intelligence" \
  --keywords "AI,beginners,machine learning" \
  --description "Plain-English AI guides for beginners"
```

List your series:

```bash
kdp-meta series-list
```

Add a book to that series:

```bash
kdp-meta book-add "The Massive AI Manual vol. 2" \
  --series "The Massive AI Manual" \
  --volume 2 \
  --keywords "AI,large language models"
```

List your books:

```bash
kdp-meta book-list
```

Render KDP-ready metadata (dry-run by default — nothing is ever submitted):

```bash
kdp-meta render "The Massive AI Manual vol. 2"
```

Output as JSON:

```bash
kdp-meta render "The Massive AI Manual vol. 2" --json
```

Show or change configuration:

```bash
kdp-meta config
kdp-meta config --endpoint https://kdp.amazon.com/mock
kdp-meta config --dry-run
```

Submit for real (requires `--execute` and a configured endpoint):

```bash
kdp-meta submit "The Massive AI Manual vol. 2" --execute
```

## Safe by default

Every `render` runs in dry-run mode unless you pass `--execute`. No metadata is sent anywhere until you explicitly opt in. The endpoint is configurable via `--endpoint` or `kdp-meta config --endpoint <url>`, so you can point it at KDP, a mock endpoint, or leave it unset for purely local organization.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

## Credit

Built by Asdale Dynamics, LLC (Indiana, formed Oct 2026) — beginner-friendly AI education, books, and practical tools for authors and small businesses.
