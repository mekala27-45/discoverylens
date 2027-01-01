# discoverylens

Discovery interview analysis in Python. Transcripts in, ranked and evidence
backed product opportunities out: pain themes by segment, jobs to be done,
workarounds people already pay for in time, willingness to pay signals,
contradictions between participants, and a saturation curve that says when
more interviews stop teaching new themes.

Live demo: https://mekala27-45.github.io/discoverylens/

## Why

Discovery notes usually die as highlighted quotes in a doc. The decision a
product team needs is sharper: which pain is broad, intense, already worked
around, and worth money, and where do participants actually disagree.
discoverylens scores every theme on those signals and keeps the redacted
quote behind every number, so a ranking can be challenged line by line.

## What it does

- Ingests JSON, CSV, or plain text transcript blocks with participant,
  segment, date, role, and turns. Invalid input is refused with every
  problem listed at once, never partially analyzed.
- Redacts emails, phone numbers, links, secrets, and card numbers at
  ingest, before any analysis or export.
- Matches ten pain themes (reporting, automation, onboarding, pricing,
  integrations, collaboration, performance, search, support, trust) with
  per mention intensity and sentiment.
- Scores opportunity per theme from participant reach, pain intensity,
  segment spread, workaround proof, and willingness to pay signals.
- Extracts jobs to be done from when / want / so-that statements,
  workarounds, and pay statements with amounts normalized to a monthly
  equivalent and a median across participants.
- Flags contradictions where participants praise and pan the same theme,
  with the segment split to check before acting.
- Tracks theme saturation across interview order.
- Exports Markdown, escaped HTML, and JSON from one report object.

## Run it

```bash
PYTHONPATH=src python -m discoverylens demo
PYTHONPATH=src python -m discoverylens eval
PYTHONPATH=src python -m discoverylens analyze examples/interviews.json
PYTHONPATH=src python -m discoverylens analyze examples/interviews.csv --format json
PYTHONPATH=src python -m discoverylens analyze examples/transcripts.txt --out reports
```

Demo result on the bundled sample: 8 participants across operations, sales,
and finance. Reporting ranks first at opportunity 73.5 across 7 of 8
participants with 5 workaround mentions. Automation is second at 67.1.
Median stated willingness to pay is $200 per month. Search and onboarding
are flagged as contradictions. Saturation reaches all 10 themes by the
seventh interview.

## Input shape

```json
[{"participant": "P01", "segment": "operations", "date": "2026-12-01",
  "role": "ops lead",
  "turns": ["Reporting is painful. I waste hours in a spreadsheet."]}]
```

CSV needs participant, segment, and transcript columns. Plain text uses
`Participant: P01 | Segment: operations` block headers.

## Architecture

Standard library only, zero dependencies. Modules split by concern:
ingest and refusal, redaction, theme lexicon, extraction of jobs, pay, and
workarounds, opportunity analysis, report rendering, sample data, and a
labeled evaluation suite. See docs/architecture.md for scoring weights and
tradeoffs.

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m discoverylens eval
```

18 unit tests and 18 evaluation gates cover ingest shapes, refusal cases,
redaction, ranking order, pay normalization, contradictions, saturation,
and export escaping. Continuous integration runs Python 3.11, 3.12, and
3.13.

## Limits

Theme matching is lexicon based, so novel vocabulary needs lexicon entries
before it counts. Intensity reads stated pain words, not tone of voice.
Willingness to pay is what participants said, which overstates what budgets
approve. Opportunity weights are a stated starting point for a team to tune,
not a law.

## Roadmap

- Per team lexicon files and theme aliases.
- Longitudinal comparison across interview rounds.
- Quote level export for research repositories.
