# DeepEval practice

A small LangChain support agent, evaluated locally with DeepEval.

| File | Purpose |
|---|---|
| `agent.py` | The agent (Claude Haiku 5.5) and its two mock tools |
| `test_agent.py` | Five test cases and three metrics (judged by Claude Sonnet 5.5) |
| `CLAUDE.md` | Tells Claude Code how to run the eval and act on the results |
| `eval_results/` | JSON output of each eval run |

## Setup

Copy the example settings file, then open `.env` and add your Anthropic API key:

```bash
cp .env.example .env
source .venv/bin/activate
```

To recreate the environment from scratch:

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
```

## Run

```bash
python agent.py "Where is my order ORD-1002?"   # try the agent
deepeval test run test_agent.py                 # evaluate it
python report.py                                # view results in your browser
```

Or ask Claude Code: **"run the eval"**. It runs the tests, reads the results, proposes fixes, and waits for your approval.

## Metrics

| Metric | Checks | Threshold |
|---|---|---|
| Answer Relevancy | The answer addresses the question | 0.7 |
| Correctness (G-Eval) | The answer matches the expected facts and behavior | 0.7 |
| Tool Correctness | The agent called the expected tools | 1.0 |

## Documentation

See [docs/DOCUMENTATION.md](docs/DOCUMENTATION.md) for the full guide with screenshots.
