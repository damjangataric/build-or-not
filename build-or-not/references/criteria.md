# Assessment criteria

Rate in this order. Write each summary as one or two plain sentences that a busy exec understands without the conversation.

## 1. Problem worth solving (`problem`)
- `statement`: the problem in the customer's terms, not the solution. "Trials take 6.5 days to send a first invoice", not "We need a wizard".
- `who`, `size` (how many, how often, how much it costs them or us), `today` (what they do now: the workaround is the real competitor).
- If the user only has a solution, ask: "What problem does this solve, and for whom? How do we know?"

## 2. The four risks (`risks`, all four required), after Marty Cagan
| Risk | Question | Low risk looks like | High risk looks like |
|---|---|---|---|
| value | Will customers buy it or choose to use it? | Tested demand, people already pay for workarounds | Only internal belief, no customer evidence |
| usability | Can users work out how to use it? | Familiar pattern, prototype tested | New interaction, complex setup, untested |
| feasibility | Can we build it with our time, skills and tech? | Known tech, solid estimate, team has done similar | New tech, vague estimate, key dependency outside the team |
| viability | Does it work for the business: sales, finance, legal, support, brand? | Fits pricing and strategy, stakeholders consulted | Margin unknown, legal or compliance questions open, sales can't sell it |

At **product** level, the viability summary must cover the business model (pricing, unit economics) **and** go-to-market (channel, who sells it, sales motion). Ask about both if they're missing.

A risk rating says **how likely this risk is to sink the bet**, not how good the idea is. Name the evidence it rests on.

## 3. Strategic fit (`fit`)
Link to a stated strategy, goal or OKR, and cite it. If no strategy document exists, say so: fit is then opinion-level at best.

## 4. Cost and opportunity cost (`cost`)
- `estimate` (one-off), `ongoing` (run, support, maintenance), `opportunity_cost` (what doesn't get done).
- For an epic, ask about cost of delay: what do we lose per month by waiting?

## 5. Alternatives (`alternatives`)
Always consider: a smaller slice or test, buy or integrate, partner, a process or people fix, and **do nothing**. Mark the recommended option `"chosen": true`. If the recommended option isn't the original idea, the call is usually `build-smaller` or `dont-build`.

## 6. Pre-mortem (`premortem`)
Three likely reasons this fails a year from now. Each one should point at a risk above or show a risk you missed. Go back and fix that risk if needed.

## Drafting the call
1. Is the problem real and big enough? If not, the call is `dont-build`, or `not-yet` if it's unknown.
2. Any risk rated **high** with evidence of 2 or less? Then `build-smaller` (test that risk first) or `not-yet`.
3. Key risks (see the level file) meet the level's evidence bar? Then `build` is possible.
4. Is a cheaper alternative nearly as good? Then `build-smaller` or the alternative.
5. Set confidence from the evidence, not from how much the call is liked. Mostly 3-4: high. Mixed: medium. Mostly 0-2: low.
Don't add up scores into one number. The page shows ratings with their evidence, which is more honest.
