# Task authoring guide

These rules keep tasks fair to the model and useful as training or evaluation data.

## Prompt

1. Describe a realistic situation in one or two sentences, then the exact API
   (signatures, types, exception classes).
2. Every behaviour a hidden test checks must be stated in the prompt. If a test fails a
   correct reading of the prompt, the prompt is wrong, not the model.
3. Prefer numbered rules over prose for edge cases. Give one or two worked examples,
   never the hidden tests themselves.
4. Say which dependencies are allowed (standard library only for every task here).

## Reference solution

- Idiomatic, readable code that a senior reviewer would approve.
- Must pass 100% of the hidden tests on Python 3.11, 3.12 and 3.13 (CI checks this).

## Hidden tests

- Deterministic: inject clocks and sleep functions, fix random seeds, no network, no wall
  clock assertions except generous upper bounds for concurrency.
- Cover the happy path, every stated edge case, every stated error, and at least one
  "scale" case where it matters (deep recursion, large inputs).
- One behaviour per test, with a name that says what broke when it fails.
- Assert on behaviour through the public API only.

## Known-bad solutions (`negatives/`)

- At least two per task, each a plausible answer with a realistic bug, not random noise.
- Each must fail at least one hidden test. `python -m evaluator validate` enforces this.
- If a bug you expect models to make is not caught, add a test, then add the negative.

## Rubric

- 0-2 per criterion, with concrete descriptions of what earns 0 and 2.
- List the mistakes seen in practice so reviewers know what to look for.

## Difficulty

- **easy**: one concept, few edge cases (retry, money rounding).
- **medium**: a spec to follow closely or a data structure with several interacting rules.
- **hard**: concurrency, immutability or a long spec where several rules interact.
