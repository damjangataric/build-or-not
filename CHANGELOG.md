# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/): patch releases are fixes only.

## [Unreleased]

### Changed
- Decision page copy and layout reviewed with the unslop writing guardrail: plain section labels ("Kill criteria", "Options considered", "Plan if we build"), no all-caps labels, one boxed level instead of nested cards, warnings without metaphors.
- Page guide gains a writing check for generated text (checkable facts, no metaphors as verdicts, no em dashes, ratios that add up), and runs the unslop skill when it is installed.
- Page design polished with the Hallmark floor rules: every colour and size from tokens on a 4px scale, visible keyboard focus, no side stripes, no eyebrow or dot-joined meta line (a hairline document line instead), balanced headings, a tinted page background, darker evidence chips that pass 4.5:1, and a meta description.
- Options are lettered A, B, C…; "option B" in any page text becomes a link, and the verdict box links the recommended option.
- Default fonts are now Piazzolla (headings) and IBM Plex Sans (text), embedded in the page so it looks the same offline and in print. Brand packs and on-the-spot styles keep their own fonts, and the bundled ones are not embedded for them.
- Sample decision: fixed "a quarter of the cost" (4 of 12 weeks is a third) and replaced unsourced claims.

## [0.1.0] - unreleased

### Added
- Guided build-or-not process at three levels (feature, epic, product): start, context, assessment, review loop, outcome.
- Four calls (build, build smaller / test first, not yet, don't build), each with a confidence level and flip facts or kill criteria.
- Evidence strength scale 0-4 on every claim; automatic warnings when a key risk rests on weak evidence, and for a product-level build with an untested key risk.
- Context-source guidance, with read-only Jira and Confluence search patterns.
- `decision.json` schema and checker; `render.py` turns it into a self-contained HTML page that prints to A4.
- Theming: a brand-system pack, a style given on the spot, or the default, with automatic contrast fixes.
- Sample decision, 8 eval cases with round 1 results, unit tests, CI, and a release workflow.
- `gaps` list ("What we don't know yet") kept apart from evidence; rules to assess before agreeing to a requested call and to cover go-to-market at product level (from round 1 evals).
