# kdp-meta

A friendly, local CLI for organizing KDP book metadata — series, categories, and keywords — with safe-by-default dry-run mode.

Built for indie authors and small presses who spend hours retyping the same metadata into Amazon KDP for every book. Credit: Asdale Dynamics, LLC.

## The problem

If you publish on Amazon KDP, you know the drill: every new book means typing (or copy/pasting) the series name, categories, and keywords one field at a time into KDP's dashboard. If you're writing a series, you retype the same values over and over. It's easy to introduce typos, end up with slightly different series names across volumes, or forget a keyword you used last time.

That adds up to hours per book — hours you'd rather spend writing.

`kdp-meta` keeps your series templates and book metadata locally, renders KDP-ready output, and never sends anything anywhere unless you explicitly say so.

## Who this is for

- Self-published authors, especially series authors
- Indie presses and small publishers (like Asdale Dynamics, LLC)
- Anyone who wants their KDP metadata organized locally before it ever touches Amazon's dashboard

## Usage

### 1. Install

```bash
cd kdp-metadata-organizer-cli
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

This installs the `kdp-meta` command on your PATH.

### 2. Initialize

```bash
kdp-meta init
```

This creates a local data folder (`~/.kdp-meta` by default) and a config file. Dry-run mode is on by default — nothing will ever be submitted accidentally.

### 3. Add a series

Reusable categories and keywords live on the series, so you only enter them once:

```bash
kdp-meta series-add "The Massive AI Manual" \
  --categories "Computers & Technology,Artificial Intelligence" \
  --keywords "AI,beginners,machine learning" \
  --description "Plain-English AI guides for beginners"
```

See your series:

```bash
kdp-meta series-list
```

### 4. Add books

Books belong to a series and inherit its categories and keywords:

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

### 5. Render KDP-ready metadata (dry-run by default)

This shows exactly what would go into KDP — nothing is sent anywhere:

```bash
kdp-meta render "The Massive AI Manual vol. 2"
```

Prefer JSON output? 

```bash
kdp-meta render "The Massive AI Manual vol. 2" --json
```

### 6. Configure your endpoint

`kdp-meta` can point at any endpoint you choose — KDP, a mock endpoint for testing, or nothing at all if you just want local organization:

```bash
kdp-meta config
kdp-meta config --endpoint https://example.com/kdp
```

### 7. Submit for real

When you're ready, pass `--execute` and an endpoint must be configured:

```bash
kdp-meta submit "The Massive AI Manual vol. 2" --execute
```

Without `--execute`, `submit` shows a dry-run preview and refuses to send anything.

## Safe by default

Every `render` runs in dry-run mode unless you pass `--execute`. No metadata leaves your computer until you explicitly opt in. The endpoint is fully configurable, so you can test against a mock URL or leave it unset for purely local use.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

All tests run offline with no network access.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

## Credit

Built by Asdale Dynamics, LLC (Indiana, formed Oct 2026) — beginner-friendly AI education, books, and practical tools for authors and small businesses. Dylan Asdale is a registered nurse turned AI author; his book *The Massive AI Manual* and hub site dylanasdale.github.io explain AI "like a friend would": plain English, step by step, never condescending.
