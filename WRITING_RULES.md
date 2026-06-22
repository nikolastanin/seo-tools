# Writing Rules: Outline → Content

Rules for turning an SEO brief/outline (produced by `seo_outline.py`) into a
finished article. On any machine, point the writer at this file:

> "Write the article from this outline and follow WRITING_RULES.md."

These rules exist because the brief is a *competitive* document and its framing
must not leak into reader-facing prose, and because drafts otherwise pick up
common AI tells.

## 1. Never reference competitors in the prose
Use the brief's competitor analysis ONLY to decide which sections and topics to
include. The reader does not care what other pages do.

- Do **not** write "no other guide covers this," "competing guides miss," "what
  rivals don't tell you," "unlike other articles," etc.
- Treat the brief's gap analysis as internal-only scaffolding.
- Internal links to the site's **own** guides are fine and encouraged.
- After drafting, scan the text for: `guide | competitor | competing | gap |
  rival | than (the) other | nobody else | unlike` and rewrite any
  reader-facing hit.

## 2. Write like a human, not a model
- **No em dashes (—) or en dashes (–) in prose.** Use periods, commas, colons,
  or parentheses. (En dashes are fine only in numeric ranges like `$120–160`.)
- Vary sentence length. Mix short, punchy lines with longer ones.
- Prefer plain verbs: "is/are/has" over "serves as/boasts/stands as."
- Cut promotional filler: "vibrant," "nestled," "must-visit," "breathtaking,"
  "definitive," "in the heart of," "showcase," "testament."
- Avoid forced rule-of-three lists and inline-header bullets (`**Label:** ...`)
  used mechanically.
- No emojis, no curly quotes, no "Let's dive in" signposting.
- For a deeper pass, run the `humanizer` and `copy-editing` skills.

## 3. Do not fabricate facts
- Don't invent prices, dates, ratings, or stats. Write price bands with a
  `*[verify]*` marker and a "prices checked [Month Year]" note instead of fake
  exact figures.
- Leave bracketed placeholders for anything only the author can supply, e.g.
  `[Add a first-person line: a hotel/street you actually stayed on]`.
  First-hand experience is the strongest E-E-A-T signal — flag it, don't fake it.
- Every dangling internal link or `#anchor` must point to a section that
  actually exists.

## 4. Respect the brief's SEO structure
- Keep the H1, slug, and meta tags from the brief (verify title ≤60 chars,
  meta description 130–150 chars).
- Primary keyword in: title, H1 (near front), URL slug, meta description,
  first 100 words, and at least one image alt.
- Work in secondary keywords naturally in headings/body. Do not stuff; do not
  force the primary keyword into every H2.
- Honor per-section word-count and format notes from the outline.

## 5. Pre-publish checklist (carry into the draft)
- [ ] No competitor-meta language (ran the scan in rule 1)
- [ ] No prose em/en dashes (ran the scan)
- [ ] Prices shown as verified bands, real "checked [Month Year]" date added
- [ ] Author bio + first-person experience lines added (not placeholders)
- [ ] Internal-link slugs and anchors confirmed against the live site
- [ ] Image alts include the primary keyword
