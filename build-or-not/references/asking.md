# Asking the user: clickable choices first

Choosing is faster than typing. Whenever the skill offers a choice, show it as **clickable options** if this session has a tool for that, and fall back to typed options only when it doesn't.

## Which tool
Check the tools available in this session. Don't name the tool to the user; just ask.
- **Claude apps (web, desktop, mobile):** the interactive-options tool (often named `ask_user_input`). It shows single-choice, multi-choice or ranking questions as tappable options at the bottom of the chat, and the user can still type instead.
- **Claude Code and the Agent SDK:** `AskUserQuestion`. 1-4 questions per call, 2-4 options each, a header of up to 12 characters, `multiSelect` for several picks. An "Other" choice for free text is added automatically.
- **Neither available:** write the options in the message as a short lettered list (A, B, C) with the recommended one first, and say the user can reply with a letter.

## How to ask
- **Keep the step label.** Put the progress in the question or header ("Start 2/5", "Review"), so the numbered steps still read in order.
- **2-4 options.** Put the recommended option first and mark it "(recommended)", with a few words on why. Each option gets a one-line description of what happens if chosen.
- **Best guess as an option.** When you can guess the answer (the decider, the level, the audience), offer the guess as the first option and "Someone else" or "Skip" as others.
- **Leave room to type.** Every card lets the user answer in their own words; never force a choice that doesn't fit.
- **Batch small questions.** Up to three related questions on one card (quick start, sharing check), not one card per turn.
- **Open questions stay open.** "What is the decision?", "What did the beta show?" and other facts are asked as plain questions, not squeezed into options.
- **Never make the choice for the user** by preselecting it in text after the card. Wait for the answer.

## Where the skill offers choices
| Step | Question | Options |
|---|---|---|
| Start | Level | Feature · Epic · Product (your proposal first, with the reason) |
| Start | Who decides and by when | Your guess · Someone else (type) · Skip |
| Start | How to work | Step by step (recommended) · Paste everything · Best guess |
| Context | Where to look for an item | The connectors available now · Upload or paste · Skip this item |
| Context | Audience (product) | Internal · External · Both |
| Review | After each draft | Accept · Challenge a rating · Add context |
| Review | A disputed rating | Keep · Change to … (the level you'd change it to) |
| Outcome | Status | Keep as draft · Mark final |
| Outcome | Sharing check, per item | Keep · Use the rewrite · Remove (several items on one card) |
| Outcome | Style, one brand pack installed | Use the <Brand> style · The Alpine look, with your initials · Another pack or colours · Default |
| Outcome | Style, several installed | One option per brand, the user's default first · Another style (`brands.md`) |
| Outcome | Style, none installed | Upload a brand pack · The Alpine look, with your initials · Give colours now · Default |
| Outcome | Verdict colours (with a brand) | Brand colours · Call colours |
| Outcome | Score | No score (recommended unless ranking) · ICE · RICE |
| Outcome | Next step | The fitting next step · Something else · Done |
| Revisit | Each check | Holds · Came true / hit / missed · No result yet (then ask what was found) |
| AI feature | Must-pass failure modes | Multi-choice over the drafted failure modes |
