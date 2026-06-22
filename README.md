# SEO Outline Generator

A terminal tool that writes competitive SEO outlines. You provide a main
keyword, secondary keywords, and competitor URLs; it generates an outline with
sections, per-section keyword placement, and **gap suggestions based on what
competitors are missing**.

It's a thin wrapper around the installed `claude-seo:seo-content-brief` skill —
that skill is the brain. This script just collects inputs, runs the `claude`
CLI headless (read-only tools), and saves the result to `output/`.

## Requirements
- `claude` CLI installed and logged in (you have v2.1.181).
- The `claude-seo` plugin installed (already present).
- Python 3.

## Quick start

```bash
cd seo-outline

# Inline lists
python seo_outline.py \
  --keyword "best online casino bonuses" \
  --secondary "no deposit bonus, free spins, welcome bonus" \
  --competitors "https://site-a.com/x, https://site-b.com/y"

# From files (better for long lists)
cp secondary.txt.example secondary.txt      # then edit
cp competitors.txt.example competitors.txt  # then edit
python seo_outline.py -k "best online casino bonuses" \
  -s secondary.txt -c competitors.txt --country UK --words 2500
```

Output prints to the terminal and is saved as
`output/<keyword-slug>_<timestamp>.md`.

## Useful flags
| Flag | What it does |
|------|--------------|
| `-k, --keyword` | **(required)** primary keyword |
| `-s, --secondary` / `--secondary-file` | secondary keywords (inline or file) |
| `-c, --competitors` / `--competitors-file` | competitor URLs (inline or file) |
| `--url` | existing page to **improve** instead of a new page |
| `--page-type` | blog / service / category-hub / comparison / product |
| `--country` / `--language` | target market and language |
| `--intent` | override auto-detected search intent |
| `--words` | target word count (defaults to competitor average) |
| `--outline-only` | lighter output: sections only |
| `--model` | model alias (default `opus`) |
| `--dry-run` | print the prompt + command without calling claude |

Start with `--dry-run` to see exactly what gets sent.

## Tuning
Edit `PROMPT_TEMPLATE` at the top of `seo_outline.py` to change the
instructions. To change the SEO methodology itself (word-count rules, gap
scoring, output structure), edit the skill at:
`~/.claude/plugins/marketplaces/AgriciDaniel-claude-seo/skills/seo-content-brief/SKILL.md`
