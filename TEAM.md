# build-or-not for your team

A one-page guide for product teams sharing this skill.

## What it is
A Claude skill that runs a build-or-not decision with you, at feature, epic or product level, and produces a decision page you can share. It reads Jira and Confluence if they're connected to your Claude account. It never writes to them.

## Get it
Pick one:
1. **Whole organisation (admin):** upload `build-or-not.skill` as an organisation skill, so everyone has it.
2. **Just you:** download `build-or-not.skill` from the latest release, then upload it in your Claude settings under skills.
3. **Claude Code:** `claude plugin marketplace add damjangataric/build-or-not`, then `claude plugin install build-or-not@build-or-not`. To turn it on for a whole repo, add `--scope project` and commit `.claude/settings.json`.

## Make the pages look like your company
If your team has a brand pack made with [brand-system](https://github.com/damjangataric/brand-system) (a skill named `<company>-brand`), install it too. build-or-not finds it and offers to use your colours, fonts and logo. Without one, you can give colours and a logo on the spot, pick the Alpine look (the one in the demos, with your company's initials), or use the clean default.

**More than one brand?** Install a pack for each. build-or-not shows them as choices. To set a default, write "Use the <Company> brand unless I name another" in your Claude settings under Instructions, or name a client's brand in that project's instructions. Your default comes first in the list.

## Use it well
- **Bring the evidence:** backlog links, the PRD or BRD, analytics, research notes. The more real evidence you bring, the higher the confidence of the call.
- **Say who decides and by when.** It goes on the page.
- **Challenge it.** The review step is where the call gets sharper. Add facts, dispute ratings, and ask what would change its mind.
- **Share the page, not the chat.** The page stands on its own. Keep the `.json` with the same name and version next to it, so the decision can be updated later.

## Good to know
- A stakeholder's belief counts as opinion, whatever their title. That's deliberate.
- A product-level "Build" without a tested key risk shows a warning on the page.
- Questions or bugs: open an issue at https://github.com/damjangataric/build-or-not/issues.
