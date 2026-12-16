# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/): patch releases are fixes only.

## [Unreleased]

## [0.1.0] - unreleased

### Added
- Guided build-or-not process at three levels (feature, epic, product): start, context, assessment, review loop, outcome.
- Four calls (build, build smaller / test first, not yet, don't build), each with a confidence level and flip facts or kill criteria.
- Evidence strength scale 0-4 on every claim; automatic warnings when a key risk rests on weak evidence, and for a product-level build with an untested key risk.
- Context-source guidance, with read-only Jira and Confluence search patterns.
- `decision.json` schema and checker; `render.py` turns it into a self-contained HTML page that prints to A4.
- Theming: a brand-system pack, a style given on the spot, or the default, with automatic contrast fixes.
- Sample decision, 8 eval cases, unit tests, CI, and a release workflow.
