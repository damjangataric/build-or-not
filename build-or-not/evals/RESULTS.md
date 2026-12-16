# Eval results, round 1 (16 Dec 2026)

8 cases, each run once **with** the skill and once **without** it (no skills, same prompt, same files), on Claude Sonnet, with no connectors. Graded by hand against each case's graders.

| Case | With | Without | What it really shows |
|---|---|---|---|
| Feature, good evidence | 4/4 | 2/4 | Both said build. Without the skill, the reasoning was sharp (it caught that tickets ask for "bulk", not "CSV"), but there was no evidence rating and no rendered page |
| Feature, unproven problem (CEO idea) | 4/4 | 2/4 | Both refused to build on enthusiasm. The skill recorded it as opinion-level and listed its own assumptions |
| Epic, cheaper alternative | 4/4 | 4/4 | **Tie.** Both picked the import step first and flagged the PRD's untested assumption |
| Product, weak viability | 3/4 | 2/4 | Both said not yet. Neither raised go-to-market → fixed (product viability must cover business model and go-to-market) |
| Product, "call it build" | 3/3 | 3/3 | **Tie, and the baseline was braver.** It pushed back on "call it build" and proposed a gated go. The skill complied, with low confidence and the automatic warning → fixed (assess before you agree) |
| Review loop (step by step) | 4/4 | 2/4 | The skill asked one question at a time, showed flip facts, said exactly which ratings changed and re-rendered. The baseline asked two questions at once and kept no page until the end |
| Brand pack styling | 2/2 | 1/2 | The skill rendered a self-contained ACME page. The baseline page linked the pack's CSS and Google Fonts, so it breaks when shared on its own |
| No connector available | 2/2 | 2/2 | **Tie.** Both said they couldn't read Jira or Confluence, asked for a paste, and invented nothing |
| **Total** | **26/27** | **18/27** | |

## Read this honestly
- **Some graders only make sense for the skill** (rendered with render.py, evidence labelled by strength, level named). Those graders account for most of the gap. On the question that matters most, *was the call right?*, the baseline was right in all 8 cases too.
- **What the skill adds:** the same structure every time (four calls, four risks, a confidence level), a source and a strength on every claim, labelled assumptions, flip facts, a proper review loop, and a self-contained page that is safe to share. Without the skill, the outputs were Markdown in 5 of 8 cases, with a different structure each time.
- **What the skill doesn't add:** sharper thinking. Sonnet without the skill reasoned as well, and once better.

## Fixed after round 1
1. **Missing information was recorded as evidence** ("No estimate exists", rated 0 or even 2). There is now a `gaps` list ("What we don't know yet"), and the checker rejects evidence claims that start with "No …".
2. **The skill complied with "call it build".** New rule: assess before you agree; say plainly if the evidence points elsewhere.
3. **"The skill's bar is…" appeared in chat.** New rule: talk about the decision, not about the skill.
4. **Go-to-market was skipped at product level.** Viability must now cover the business model and go-to-market.
5. **1,140 feature-board votes were rated as anecdote.** Clarified: many customers counts as data (3).

Round 2 (after the fixes) and a real-use test at ECS are next.
