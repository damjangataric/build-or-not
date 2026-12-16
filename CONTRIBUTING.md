# Contributing

Thanks for helping.

## Principles
- **Evidence first.** The skill must never present an unsourced claim as fact. Keep that true in code, references and examples.
- **Standard library only** for scripts. Optional dependencies must degrade gracefully (the schema test skips without `jsonschema`).
- **Data then page.** Change what goes into `decision.json` and how `render.py` shows it. Never hand-write decision pages.
- **Small SKILL.md.** Detail goes in `references/`, loaded only when needed.

## Before a pull request
```bash
cd tests && python -m unittest
python build-or-not/scripts/render.py examples/self-serve-onboarding/decision.json -o /tmp/decision.html
```
If you change the example, copy it to `build-or-not/assets/example-decision.json` too (a test checks they match). If you change the page, re-render `docs/index.html` and `docs/brand-pack.html`.

## Test cases
`build-or-not/evals/` uses the `claude plugin eval` layout. From `build-or-not/`: `claude plugin eval . --allow-tools Write,Edit,Bash --scaffold`. These are real model runs and cost tokens.
