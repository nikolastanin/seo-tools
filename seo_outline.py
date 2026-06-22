#!/usr/bin/env python3
"""
SEO Outline Generator
=====================

A headless terminal wrapper around the `claude-seo:seo-content-brief` skill.

You give it a main keyword, a list of secondary keywords, and a list of
competitor URLs. It builds a structured prompt, runs the `claude` CLI in
non-interactive (-p/--print) mode so the skill auto-generates a competitive
SEO outline (sections + per-section keyword guidance + competitor gap
suggestions), and saves the result to a markdown file under ./output/.

The "brain" lives in the skill, not here. This script only collects inputs,
constructs the prompt, runs claude headless with read-only tools allowed, and
writes the output. Edit PROMPT_TEMPLATE below to tweak instructions.

Usage examples
--------------
  # Inline lists (comma-separated)
  python seo_outline.py \
      --keyword "best online casino bonuses" \
      --secondary "no deposit bonus, free spins, welcome bonus, casino cashback" \
      --competitors "https://askgamblers.com/x, https://casino.org/y"

  # From files (one item per line — easier for long lists)
  python seo_outline.py \
      --keyword "best online casino bonuses" \
      --secondary-file secondary.txt \
      --competitors-file competitors.txt \
      --page-type comparison --country UK --words 2500

  # Improve an existing page instead of a new one
  python seo_outline.py -k "casino bonuses" -s secondary.txt -c competitors.txt \
      --url https://mysite.com/bonuses --outline-only
"""

import argparse
import datetime as _dt
import os
import re
import subprocess
import sys


# ---------------------------------------------------------------------------
# Prompt template — this is the instruction handed to the skill.
# ---------------------------------------------------------------------------
PROMPT_TEMPLATE = """\
Use the seo-content-brief skill to produce a {mode_word} for the keyword below.

I am giving you the competitor URLs directly — FETCH and analyze each one for
its H2/H3 structure, depth, and coverage. Do not rely on a live SERP API.
Then build the outline and explicitly call out topic, depth, and quality gaps
that these competitors are missing, with concrete sections I should add to win.

PRIMARY KEYWORD:
{keyword}

SECONDARY / SUPPORTING KEYWORDS (work these into headings and body naturally,
with per-section placement guidance):
{secondary}

COMPETITORS TO ANALYZE (fetch each, score, and gap-analyze):
{competitors}
{optional_block}
REQUIREMENTS:
- Follow the skill's output format exactly.{outline_only_line}
- For every section, give a word-count target, a content-format note, and
  which keyword(s) belong in that heading/body.
- Include a dedicated "Content Gaps & Opportunities" section listing, per
  competitor, what they are MISSING that I should cover.
- End with recommended meta title + meta description and 3-5 internal-link
  anchor suggestions.
- Output clean markdown only. Do not write any files — just print the brief.
"""


def _read_list_file(path):
    """Read a file of one item per line, ignoring blanks and # comments."""
    items = []
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#"):
                items.append(line)
    return items


def _split_inline(value):
    """Split a comma- or newline-separated inline list."""
    if not value:
        return []
    parts = re.split(r"[,\n]", value)
    return [p.strip() for p in parts if p.strip()]


def _collect(inline, file_path, label):
    items = _split_inline(inline) if inline else []
    if file_path:
        items += _read_list_file(file_path)
    if not items:
        sys.exit(f"Error: no {label} provided. Use --{label} or --{label}-file.")
    return items


def _as_bullets(items):
    return "\n".join(f"- {it}" for it in items)


def _slugify(text):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:50] or "outline"


def build_prompt(args, secondary, competitors):
    optional = []
    if args.url:
        optional.append(
            f"EXISTING PAGE TO IMPROVE (use 'improve' mode — keep what is "
            f"strong, add what is missing):\n{args.url}"
        )
    if args.page_type:
        optional.append(f"PAGE TYPE: {args.page_type}")
    if args.country:
        optional.append(f"TARGET COUNTRY / MARKET: {args.country}")
    if args.language:
        optional.append(f"CONTENT LANGUAGE: {args.language}")
    if args.intent:
        optional.append(f"SEARCH INTENT (override auto-detect): {args.intent}")
    if args.words:
        optional.append(f"TARGET WORD COUNT: ~{args.words} words")
    if args.notes:
        optional.append(f"ADDITIONAL CONTEXT: {args.notes}")

    optional_block = ""
    if optional:
        optional_block = "\n" + "\n".join(optional) + "\n"

    return PROMPT_TEMPLATE.format(
        mode_word="content outline" if args.outline_only else "content brief",
        keyword=args.keyword,
        secondary=_as_bullets(secondary),
        competitors=_as_bullets(competitors),
        optional_block=optional_block,
        outline_only_line=(
            "\n- Use the skill's OUTLINE-ONLY mode (skip the full competitor "
            "scoring table and E-E-A-T section)." if args.outline_only else ""
        ),
    )


def main():
    parser = argparse.ArgumentParser(
        description="Generate a competitive SEO outline/brief via the "
                    "claude-seo content-brief skill (headless).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-k", "--keyword", required=True,
                        help="Primary/main keyword to target.")
    parser.add_argument("-s", "--secondary",
                        help="Secondary keywords, comma-separated.")
    parser.add_argument("--secondary-file",
                        help="File with one secondary keyword per line.")
    parser.add_argument("-c", "--competitors",
                        help="Competitor URLs, comma-separated.")
    parser.add_argument("--competitors-file",
                        help="File with one competitor URL per line.")

    parser.add_argument("--url",
                        help="Existing page URL to improve (enables improve mode).")
    parser.add_argument("--page-type",
                        help="blog | service | category-hub | comparison | product")
    parser.add_argument("--country", help="Target market, e.g. US, UK, DE.")
    parser.add_argument("--language", help="Content language, e.g. en, de.")
    parser.add_argument("--intent",
                        choices=["informational", "commercial",
                                 "transactional", "navigational"],
                        help="Override the auto-detected search intent.")
    parser.add_argument("--words", type=int, help="Target word count.")
    parser.add_argument("--notes", help="Any extra context for the brief.")

    parser.add_argument("--outline-only", action="store_true",
                        help="Lighter output: sections only, skip scoring/E-E-A-T.")
    parser.add_argument("--model", default="opus",
                        help="Claude model alias or id (default: opus).")
    parser.add_argument("--out-dir",
                        default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                             "output"),
                        help="Where to save the outline (default: ./output).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Print the prompt and the claude command, then exit.")

    args = parser.parse_args()

    secondary = _collect(args.secondary, args.secondary_file, "secondary")
    competitors = _collect(args.competitors, args.competitors_file, "competitors")

    prompt = build_prompt(args, secondary, competitors)

    # Read-only tools only: fetch competitor/site pages, search, read local files.
    # No Write/Edit/Bash — we capture stdout and save it ourselves.
    cmd = [
        "claude", "-p", prompt,
        "--model", args.model,
        "--allowedTools", "WebFetch", "WebSearch", "Read", "Glob", "Grep",
        "--disallowedTools", "Write", "Edit", "Bash",
        "--no-session-persistence",
    ]

    if args.dry_run:
        print("=== PROMPT ===\n")
        print(prompt)
        print("\n=== COMMAND ===\n")
        print(" ".join(repr(c) if " " in c else c for c in cmd))
        return

    os.makedirs(args.out_dir, exist_ok=True)
    stamp = _dt.datetime.now().strftime("%Y%m%d_%H%M")
    out_path = os.path.join(args.out_dir, f"{_slugify(args.keyword)}_{stamp}.md")

    print(f"Keyword:     {args.keyword}")
    print(f"Secondary:   {len(secondary)} keywords")
    print(f"Competitors: {len(competitors)} URLs")
    print(f"Model:       {args.model}")
    print(f"Mode:        {'outline-only' if args.outline_only else 'full brief'}")
    print("\nRunning claude (this fetches competitors and can take a minute)...\n")

    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
    except FileNotFoundError:
        sys.exit("Error: `claude` CLI not found on PATH. Install Claude Code first.")

    if result.returncode != 0:
        sys.stderr.write(result.stderr or "claude exited with an error.\n")
        sys.exit(result.returncode)

    output = result.stdout.strip()
    if not output:
        sys.exit("Error: claude returned no output.\n" + (result.stderr or ""))

    header = (
        f"<!-- Generated {stamp} | keyword: {args.keyword} | "
        f"competitors: {len(competitors)} -->\n\n"
    )
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(header + output + "\n")

    print(output)
    print(f"\n✓ Saved to {out_path}")


if __name__ == "__main__":
    main()
