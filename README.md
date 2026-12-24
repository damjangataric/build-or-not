# build-or-not

[![CI](https://github.com/damjangataric/build-or-not/actions/workflows/ci.yml/badge.svg)](https://github.com/damjangataric/build-or-not/actions/workflows/ci.yml)

**A Claude skill that guides product leaders to a clear build-or-not decision on a feature, epic or product, with sourced evidence and a decision page anyone can read in 30 seconds.**

[![The top of a sample decision page in Vertigoat's night blue and orange: verdict "Build smaller, test first", the reasons with evidence chips, and what would change our mind](docs/images/decision-sample.png)](https://damjangataric.github.io/build-or-not/)

*A sample decision for Vertigoat, a made-up company that gets parcels to places vans give up on, in Vertigoat's own brand. [Open the full sample page](https://damjangataric.github.io/build-or-not/), or [the same page in the default look](https://damjangataric.github.io/build-or-not/default-look.html), which is what you get without a brand pack.*

Created by [Damjan Gataric](https://github.com/damjangataric). For CPOs, Heads of Product, and Principal and Senior PMs.

---

## Why

Most "should we build this?" calls are made on opinion, in meetings, and written up afterwards, if at all. PM toolkits give you frameworks (RICE, ICE, Kano), but you still have to pick one, find the evidence, and explain the call to people who weren't in the room.

build-or-not runs the whole decision with you:

- **It asks for context, and says where to find it.** Backlog, PRDs, BRDs, research, strategy decks, analytics. It reads Jira and Confluence directly when they're connected (read only), and other tools such as Notion or Drive when available.
- **It rates the evidence.** Every claim gets a source and a strength, from assumption to tested (after Itamar Gilad's confidence meter). A senior opinion is still an opinion.
- **It assesses the bet properly.** Is the problem worth solving, Marty Cagan's four risks (value, usability, feasibility, viability), strategic fit, cost and opportunity cost, the alternatives including "do nothing", and a pre-mortem.
- **It loops on what matters.** It names the **flip facts**: missing facts that would change the call. It offers to go through what is still open, one question at a time with answers to tap: yes, ask me later, or no. Then it updates only what changed.
- **It comes back to the call.** Bring the decision back when results are in: it checks each flip fact, kill criterion and metric it set, and shows what changed and whether the call still holds.
- **It hands AI features on.** For an AI feature it drafts the quality bar to agree before the build, for [ship-ai-or-not](https://github.com/damjangataric/ship-ai-or-not) to check the built feature against.
- **It can add a score.** If you rank ideas with ICE or RICE, it adds one, built from the assessment, with confidence set by the evidence, not by feel.
- **It ends in a page worth sharing.** One of four calls, each with a confidence level, plus the reasons, risks, metrics, kill criteria and every source. The page is self-contained HTML that prints cleanly to PDF, in your brand if you have a [brand-system](https://github.com/damjangataric/brand-system) pack. No pack? Pick the [Alpine look](https://damjangataric.github.io/build-or-not/alpine-look.html), the one in the demos, with your company's initials on top.

## Three levels, one process

| | Feature | Epic | Product |
|---|---|---|---|
| Example | "Add bulk export?" | "A quarter on self-serve onboarding?" | "Launch a payroll product?" |
| Run time | 10-20 min | 30-60 min | 1-2 h, can resume |
| Adds | — | Outcome metric, cost of delay, slicing, dependencies | Market, business model, go-to-market, viability |
| Evidence needed for "Build" | Anecdote or better | Data on value | Data on value and viability. A warning shows if the key risk is untested |

**Process:** start (decision, level, who decides) → context → assessment → review loop → decision page.

**The four calls:** **Build** · **Build smaller / test first** · **Not yet** (it names the facts that would decide it) · **Don't build** (it says what to do instead).

## Install

**Claude apps:** download [`build-or-not.skill`](https://github.com/damjangataric/build-or-not/releases/latest/download/build-or-not.skill) from the [latest release](https://github.com/damjangataric/build-or-not/releases/latest), then add it as a skill where your Claude settings allow uploading skills. On Team and Enterprise plans, an admin may need to enable skills, or can add it for the whole organisation.

**Claude Code:** install it as a plugin:
```bash
claude plugin marketplace add damjangataric/build-or-not
claude plugin install build-or-not@build-or-not
```
Or copy the folder by hand: `cp -r build-or-not/build-or-not ~/.claude/skills/`.

Requirements: Python 3.8+ (Claude's code environment has it). Standard library only.

## Use

Just ask:
- *"Should we build SSO for enterprise? The epic is SEC-88 in Jira and the PRD is in Confluence."*
- *"Our CEO wants an AI assistant in the app. Should we build it? Best guess is fine."*
- *"Here's the PRD and funnel data for the onboarding wizard. Go or no-go?"*
- *"Pressure-test this roadmap item before I take it to leadership."*
- *"Here's last quarter's decision.json and the beta results. Does the call still hold?"*

There are three ways to work: **step by step** (one question at a time), **paste everything** (it sorts it out), or **best guess** (it drafts and labels every assumption).

## What you get

- `decision.json`: the working file Claude keeps up to date. You can re-render it, resume later, or edit it.
- `<title>-decision-v1.html`: the decision page.
- `<title>-decision-v1.pdf`: the same page as a PDF.
- `<title>-decision-v1.json`: the saved state behind that page. Bring it back later to revisit the call.

The number in the name goes up each time something changed, and the page shows it, so the highest number in your downloads is the latest.

The page puts the call, the summary, the confidence, a strip with the four risk ratings and the evidence behind them, the reasons and what would change our mind above the fold. Below that come the problem, the four-risk scorecard, fit and cost, the options considered, a pre-mortem, metrics and kill criteria, the quality bar for an AI feature, the open questions, and the evidence list with sources and assumptions in a folded appendix (open in print). A revisit opens with what changed since the earlier decision. Sample pages, all from Vertigoat: [a revisit](https://damjangataric.github.io/build-or-not/revisit.html) and [an AI feature](https://damjangataric.github.io/build-or-not/ai-feature.html).

**Optional: a writing skill.** If you have a skill that edits text so it doesn't sound machine-written, the page's texts go through it first, whatever it is called. One example is [unslop](https://github.com/jlwin/unslop_ai) by Jean-Luc Winkler (MIT, English and German).

## Honest limits

- **Evals, round 1:** 26/27 with the skill vs 18/27 without, over 8 cases on Sonnet. That overstates it: several graders only make sense for the skill, and **the baseline made the right call in all 8 cases too**. The skill's value is consistency, sourced and rated evidence, a real review loop, and a page that's safe to share, not sharper thinking. Full table and the fixes made since: [evals/RESULTS.md](build-or-not/evals/RESULTS.md).
- **Connectors are read only.** It doesn't write comments or pages back to Jira or Confluence.
- **It won't invent numbers.** If nobody has a figure, it asks, or records the gap as a labelled assumption. Weak inputs give low-confidence calls, which is the point.
- **The page is in English by default.** Set `lang` in `decision.json` for other languages; the labels are not translated yet.

## Credits

Built on ideas from Marty Cagan (four product risks), Teresa Torres (continuous discovery, opportunity before solution), Itamar Gilad (confidence meter, evidence-guided), Gary Klein (pre-mortem), Annie Duke (kill criteria), Don Reinertsen (cost of delay) and Amazon's working-backwards practice. None of their text is reproduced.

Page design polished with the floor rules of [Hallmark](https://github.com/Nutlope/hallmark) (MIT). Default fonts: [Piazzolla](https://github.com/huertatipografica/piazzolla) by Huerta Tipográfica and [IBM Plex Sans](https://github.com/IBM/plex) by IBM, plus [Archivo](https://github.com/Omnibus-Type/Archivo) by Omnibus-Type in the Alpine look, all under the SIL Open Font License 1.1 (licence texts in `build-or-not/assets/fonts/`).

## Licence

MIT. See [LICENSE](LICENSE). If you build on it, a credit is appreciated: see [CITATION.cff](CITATION.cff).
