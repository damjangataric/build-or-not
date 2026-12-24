# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/): patch releases are fixes only.

## [0.6.0] - 2026-12-24

### Changed
- **It uses the writing skill you have.** If you have a skill that edits text so it doesn't sound machine-written, the page's texts go through it first, whatever it is called. It is found by what it does, so a skill with a similar name that restyles screens is left out. Claude says which one it used. Without one, everything works as before.
- **The whole summary is on page 1 of the PDF.** The two cards under the call print side by side. With very long texts, they move to page 2 together. No box is cut in half between two pages, also with long texts, and a title stays with what follows it.
- **"Kill criteria" and "First step" start at the same height.**
- **An example says so.** The example pages say "all numbers are made up" next to the logo. Set `made_up` for your own test page to get the same label.
- **More white space in the two boxes with the reasons and what would change the call**, at the sides and between the rows.

## [0.5.0] - 2026-12-24

### Added
- **A writing check on every page.** A script looks through the page's texts for wording that reads as machine-written: stock phrases, vague praise, "not only X but Y", em dashes, leftovers of the chat and unfilled placeholders. Claude gets the place and the reason, rewrites it, and keeps your numbers, names, sources and quotes. It works without the unslop skill, which still runs first if you have it. The phrase lists are English; leftovers and placeholders are found in every language.

### Changed
- The background around the page is a step deeper, so the page and its appendix stand out from it. The PDF still prints on white.

## [0.4.0] - 2026-12-24

### Added
- **It offers to go through the open questions with you.** When a page still has something open, you get three buttons: yes, ask me later, or no. Yes asks one question at a time, starting with the ones that could change the call, with likely answers to tap, and then updates the page. "Don't know yet" and "Stop here" always work. After "ask me later" it offers again before you finish, or when you come back to the page; after "no" it doesn't.

## [0.3.0] - 2026-12-24

### Added
- **The Alpine look.** Like the demo pages? Your own page can have the same colours, font and layout, with your company's name and its initials in a square where a logo would be. Blue Lantern becomes BL, Paperkite becomes P, ECS stays ECS, and you can choose other letters. Without a company name the page has no initials. Say "Use the Alpine look" in your Claude instructions to make it your default.
- `company`, an optional field in the saved decision, holds the name for that look.

### Fixed
- A page without a logo no longer starts with an empty gap when it is shown inside a preview.

## [0.2.5] - 2026-12-23

### Fixed
- **You always get a PDF.** The page's Save as PDF button can't work in a preview inside the Claude app, because printing is blocked there. Every version now comes with its PDF as a separate file, and the button is hidden inside a preview. It still works when you open the page in a browser.

## [0.2.4] - 2026-12-23

### Fixed
- The PDF no longer ends with a page that holds only the footer. Evidence rows print slightly closer together, and the footer stays with the text before it.
- In the PDF, headings, their notes and column titles stay with what follows, and a label such as "Estimate" stays with its value.

## [0.2.3] - 2026-12-23

### Changed
- The live samples and the README image use Vertigoat's brand. The first sample is also there in the default look (`docs/default-look.html`), and the old brand-pack link forwards to the main sample.

### Fixed
- The line with the decision, level, status and dates always stays in one row. With a wide brand font, its last item could drop to a second row in the PDF, next to a stray divider. A long decision title now takes a second line inside its own column.
- Pages in a brand's colours no longer have a thick bar along the top.
- The verdict box no longer shows a thin pale outline around its dark part, which was easy to see in brands with large corners.

## [0.2.2] - 2026-12-23

### Changed
- The samples now follow one made-up company, Vertigoat, which gets parcels to places vans give up on: rerouting your own parcel (with its revisit three months later), arrival times from an AI assistant, and a delivery API for resorts. The brand-pack page uses Vertigoat's brand, made with brand-system 0.3.4.
- In the revisit sample, a flip fact came true and changed the call, so the page shows what that looks like.

### Fixed
- Pages in a brand's colours looked almost all white and grey, with only the accent showing. They now follow the 60-30-10 rule for every brand: a light page, then the primary colour and a pale shade of it (page surround, verdict box, "What would change our mind", evidence line, appendix), then the accent (the call, rules, marks). The call is written in the accent on the primary colour, or in light or dark text where a brand's accent would be hard to read on it. Small text on the tinted panels is darker, so it stays easy to read. The PDF stays white.
- Risk, evidence and check labels on branded pages were always green, brown and red, whatever the brand. They now use shades of the primary colour plus the accent: the accent marks what needs attention, and darker evidence tags are stronger. The words are the same. `--verdict-colours semantic` keeps the fixed colours.
- The recommended option stands out without relying on colour: a thick border, a filled card and a solid "Recommended" label.
- Open risk rows no longer touch the lines around them, and their corners stay small.
- The appendix starts with one thin line instead of a double one, and the footer note takes two even rows.
- When a brand has a bright accent for dark areas and a darker one for text, fills use the bright one and links the darker one.

## [0.2.1] - 2026-12-22

### Fixed
- **Several brand packs work side by side.** build-or-not assumed one installed pack. It now shows every installed brand as a choice, with your default first, and skips the question when you name a brand ("use the ACME brand"). The default comes from your Claude instructions or the project's instructions (`references/brands.md`).
- The style question no longer offers a brand when none is installed.

## [0.2.0] - 2026-12-22

### Added
- Revisit an earlier decision: `scripts/revisit.py old.json -o new.json` copies the decision, records the earlier call, and turns its flip facts, kill criteria and success metrics into checks (open, holds, triggered). The page opens with what changed since the earlier date, shows "was" next to changed risk ratings and the earlier call in the verdict box, and keeps a trail of earlier calls. It warns when a kill criterion was hit or a flip fact came true but the call stayed the same.
- AI features: an `ai_bar` with failure modes, definitions and the pass rate needed before launch, shown as "Quality bar for the AI" with a pointer to ship-ai-or-not. Field names match ship-ai-or-not, so it can pick the bar up.
- Summary strip under the verdict: the four risk ratings with the strength of their evidence, the evidence count and open questions, and a revisit's checks, each linked to its detail.
- Quick start: a Jira key or link, a Confluence page, pasted docs or an earlier `decision.json` go straight to a first draft, with gap questions asked in one batch with best guesses.
- Optional ICE or RICE score (`score`), off unless the user wants it: impact, ease, reach and effort each cite evidence or say whose estimate they are, and confidence is worked out from the evidence strength behind impact, never typed in. The page shows the formula with its parts in a "Score" section and says the call rests on the risks and evidence, not the number.
- Versions in file names: the page, PDF and saved state download as `<title>-decision-v1.html`, `.pdf` and `.json`. The number goes up only when something changed, shows on the page, and carries on through a revisit. `render.py -o page.html` still writes an exact name.
- Clickable choices: every choice in the process (level, how to work, review, sharing check, style, score, revisit checks) is asked with the app's choice tool when the session has one (interactive options in Claude apps, `AskUserQuestion` in Claude Code), with the step label kept and typed options as the fallback (`references/asking.md`). From the first v0.2 test.
- Samples: a revisit of the onboarding decision, an AI reply-drafts feature with a quality bar, and a partner booking API with two audiences and a stated edge.

### Changed
- The four risks read as one row each, built for skimming: a faint number, the risk, its rating, the takeaway and the evidence meter. The whole row opens a panel with the question, the ratings per audience side by side, the stated edge and the sources, each source shown once. Rows start closed on screen and print open. From the v0.2 test.
- The evidence appendix is set apart from the decision under its own heading and band, and starts on a new page in the PDF. From the v0.2 test.
- Evidence moves to a folded appendix at the end of the page (open in print and in the PDF, and opened by any evidence chip); "What we don't know yet" is its own section.
- Printed pages and the PDF are white, whatever the screen background: a brand's light grey or cream printed as a grey slab. Cards and the summary strip keep hairline borders in print, and the long top cards can break across pages so page 1 isn't left half empty. From the first v0.2 test.
- On a phone, the metrics, evidence, check and quality-bar tables become labelled cards.

## [0.1.0] - 2026-12-17

First release.

### Added
- Guided build-or-not process at three levels (feature, epic, product): start, context, assessment, review loop, outcome.
- Four calls (build, build smaller / test first, not yet, don't build), each with a confidence level and flip facts or kill criteria.
- Evidence strength scale 0-4 on every claim; automatic warnings when a key risk rests on weak evidence, and for a product-level build with an untested key risk.
- Context-source guidance, with read-only Jira and Confluence search patterns.
- `decision.json` schema and checker; `render.py` turns it into a self-contained HTML page that prints to A4.
- Theming: a brand-system pack, a style given on the spot, or the default, with automatic contrast fixes.
- Sample decision, 8 eval cases with round 1 results, unit tests, CI, and a release workflow.
- `gaps` list ("What we don't know yet") kept apart from evidence; rules to assess before agreeing to a requested call and to cover go-to-market at product level (from round 1 evals).

### Added after the first real run (a product-level decision)
- Brand packs without `css/brand.css`: the theme reads brand-system `tokens.json` (colour roles, font families, radius), takes PNG or JPG logos and picks the light-background variant marked primary in `brand.json`. `--brand` also takes a zipped pack, and the skill asks once for an upload when no pack is installed.
- Brand fonts from Google Fonts load on the page (`brand.json` font source `google-fonts`, or `google_fonts` in a style given on the spot).
- Light brand accents (such as yellow) stay on the page as fills: verdict box, a rule under the question, section marks, the chosen option. Only links switch to a darker colour.
- With a brand pack or style the verdict box uses the brand accent; `--verdict-colours semantic` keeps the green, blue, amber and red call colours.
- Dual-purpose products: `audience` (internal, external, both) and per-audience value and viability ratings (`by_audience`), shown in the risk table.
- `differentiator`: the user's view of what sets the idea apart, shown in its risk row; the pre-mortem must test it.
- Sharing check before the final page (`references/sharing.md`): the user can speak candidly, and anything sensitive (views about named people, personal motives, things said in confidence, people data, client names, confidential numbers) reaches the page only after they choose keep, rewrite or remove. The renderer prints `sharing note` lines for emails, phone numbers and confidence markers.
- Competitor comparison on how a product wins, not only what it offers: medium and channel (mobile app, web, Slack or Teams, email, a host platform), buyer and user, pricing model, core mechanic and content source. The skill asks where the user's idea stands on each, and puts undecided ones in gaps. Epics also ask which surface users will meet the work on.
- PDF export: a **Save as PDF** button on the page (hidden in print), and `render.py --pdf` saves an A4 PDF next to the page with a headless Chrome, Chromium or Edge when one is installed.
- `skipped`: questions the user skipped stay empty; the checker refuses a skipped field that has a value.
- Guidance: ask what return is expected (revenue, savings, references, hiring, learning) before pricing; ask about the delivery platform (web, iOS, Android) and what the first version ships on; check whether a smaller slice is a one-way door (tenancy, data model, platform) and prefer an architecture-ready, feature-light slice; let the user choose where the case against the call appears, as long as it stays on the page; keep the question to 15 words or fewer.

### Changed during testing
- The question heading uses the full page width (it was capped at 24 characters a line and balanced), so long questions no longer wrap into a narrow column.
- In print, the two top cards stack instead of splitting across pages.
- Decision page copy and layout reviewed with the unslop writing guardrail: plain section labels ("Kill criteria", "Options considered", "Plan if we build"), no all-caps labels, one boxed level instead of nested cards, warnings without metaphors.
- Page guide gains a writing check for generated text (checkable facts, no metaphors as verdicts, no em dashes, ratios that add up), and runs the unslop skill when it is installed.
- Page design polished with the Hallmark floor rules: every colour and size from tokens on a 4px scale, visible keyboard focus, no side stripes, no eyebrow or dot-joined meta line (a hairline document line instead), balanced headings, a tinted page background, darker evidence chips that pass 4.5:1, and a meta description.
- Options are lettered A, B, C…; "option B" in any page text becomes a link, and the verdict box links the recommended option.
- Default fonts are now Piazzolla (headings) and IBM Plex Sans (text), embedded in the page so it looks the same offline and in print. Brand packs and on-the-spot styles keep their own fonts, and the bundled ones are not embedded for them.
- Sample decision: fixed "a quarter of the cost" (4 of 12 weeks is a third) and replaced unsourced claims.
