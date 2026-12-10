# deepeval-practice

A LangChain `create_agent` support agent (`agent.py`, Claude Haiku) evaluated locally with DeepEval (`test_agent.py`, Claude Sonnet as judge).

## Eval workflow

When asked to run the eval:

1. Run: `source .venv/bin/activate && deepeval test run test_agent.py`
2. Read the newest `eval_results/test_run_*.json`. For each metric, look at `success`, `score`, `threshold`, `reason` and `error`.
3. Report the results: pass/fail per test case, and the judge's reason for each failure.
4. For each failure, find the root cause and propose a specific change (show the diff).
5. **Stop and wait for the user's approval. Do not edit any file before they approve.**
6. After approval, apply the change, rerun the eval, and compare with the previous run.

Never lower a threshold, or change or remove a test case, just to make a test pass. If a test case or metric itself looks wrong, say so and propose that as a separate change.
