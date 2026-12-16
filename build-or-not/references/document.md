# Writing the decision page

The reader is a busy leader who wasn't in the conversation. They should get the call in 30 seconds and trust it in 5 minutes.

## Fields and how to write them
- `title`: short name of the thing ("Self-serve onboarding for mid-market"). `question`: the decision as a yes/no question.
- `verdict.summary`: one or two sentences: the call, the main reason, and what happens next. No hedging words like "potentially" or "might consider".
- `reasons`: 3-5, most important first. Each one is a complete sentence with a number or fact, citing evidence ids. Include the strongest reason **against** the call if it's material: readers trust a page that shows the other side.
- `flip_facts` (or `next.kill_criteria` for build calls): see review.md.
- `problem`, `risks`, `fit`, `cost`, `alternatives`, `premortem`: see criteria.md.
- `next.metrics`: metric, target with today's value, and date. Measurable, and owned by the team.
- `next.first_step`: one concrete action for next week, not "align with stakeholders".
- `next.instead` (for dont-build and not-yet): what the team does with the time.
- `assumptions`: everything unsourced, each with `by` (the user, a named role, or "Claude, not checked").
- `decider`, `prepared_by`: roles are fine; use names only if the user gives them.

## Style
- Plain words, short sentences, active voice. Numbers as digits, with units and dates.
- Use the customer's and the company's own terms, not framework jargon. "Will customers use it?" beats "value risk is elevated".
- Same language as the user. Set `lang` if it isn't English.
