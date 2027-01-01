# Architecture

## Pipeline

Ingest refuses invalid input with every problem listed, redacts contact and
secret shapes before storage, then analysis runs in one deterministic pass:
theme matching with intensity and sentiment per mention, extraction of jobs,
workarounds, and pay statements, contradiction and saturation tracking, and
segment rollups. Reports render Markdown, HTML, and JSON from the same
result object so formats cannot disagree.

## Opportunity score

Score is 0 to 100: participant reach 34 percent, mean pain intensity 28,
segment spread 14, workaround proof 12, willingness to pay proof 12. Reach
leads because a pain one segment feels deeply is a segment feature, while a
pain most participants name unprompted is a product problem. Workaround and
pay signals count as proof people already spend time or money, which
separates stated annoyance from budgeted pain. Weights live in one place in
analyze.py so a team can argue with them and change them.

## Decisions

- Lexicon themes over clustering: discovery samples are small, and a named
  theme a researcher can audit beats a cluster nobody can label. The cost
  is vocabulary coverage, named in the README limits.
- Redaction at ingest, not export: raw contact details never reach quotes,
  reports, or logs.
- Contradictions are reported, not averaged away: mixed sentiment on one
  theme usually means segments differ, and the segment split is printed
  with the flag.
- Saturation counts first theme appearance in interview order, matching
  how researchers judge whether another interview will teach anything new.
- Pay amounts normalize to monthly equivalents so yearly and per seat
  statements compare on one scale, with the raw statement kept as evidence.
