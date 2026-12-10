"""Build a local HTML report from DeepEval results. Run with: python report.py"""

import json
import webbrowser
from html import escape
from pathlib import Path

RESULTS = Path(__file__).parent / "eval_results"
OUTPUT = RESULTS / "report.html"

CSS = """
:root { --bg:#f7f7f8; --card:#fff; --text:#1c1c1e; --muted:#666a73; --line:#e3e4e8;
        --pass:#137a3a; --fail:#c0262d; }
@media (prefers-color-scheme: dark) {
  :root { --bg:#161618; --card:#222225; --text:#ececee; --muted:#9a9da6; --line:#35363b;
          --pass:#4cc97a; --fail:#ff6b70; }
}
body { font: 15px/1.5 -apple-system, system-ui, sans-serif; background: var(--bg);
       color: var(--text); max-width: 960px; margin: 0 auto; padding: 24px; }
.muted { color: var(--muted); }
.stats { display: flex; gap: 12px; margin: 16px 0 24px; flex-wrap: wrap; }
.stat, details { background: var(--card); border: 1px solid var(--line); border-radius: 10px; }
.stat { padding: 12px 20px; }
.stat b { display: block; font-size: 24px; }
details { margin-bottom: 10px; padding: 12px 16px; }
summary { cursor: pointer; font-weight: 600; }
.pass { color: var(--pass); } .fail { color: var(--fail); }
.badge { display: inline-block; width: 48px; }
.text { white-space: pre-wrap; margin: 2px 0 12px; }
table { width: 100%; border-collapse: collapse; }
th, td { text-align: left; vertical-align: top; padding: 8px; border-top: 1px solid var(--line); }
td:nth-child(2), td:nth-child(3) { white-space: nowrap; }
"""


def load(path):
    return json.loads(path.read_text())


def tool_names(case, key):
    return ", ".join(t["name"] for t in case.get(key) or []) or "none"


def change(score, old):
    """Show how a score moved since the previous run."""
    if score is None or old is None or abs(score - old) < 0.005:
        return ""
    css, arrow = ("pass", "▲") if score > old else ("fail", "▼")
    return f' <span class="{css}">{arrow} {abs(score - old):.2f}</span>'


def render_case(case, old_scores):
    passed = case.get("success")
    rows = ""
    for m in case.get("metricsData") or []:
        css = "pass" if m.get("success") else "fail"
        score = m.get("score")
        shown = "error" if score is None else f"{score:.2f}"
        delta = change(score, old_scores.get((case["name"], m["name"])))
        reason = m.get("error") or m.get("reason") or ""
        rows += (f"<tr><td>{escape(m['name'])}</td>"
                 f'<td class="{css}"><b>{shown}</b>{delta}</td>'
                 f"<td>{m.get('threshold')}</td><td>{escape(reason)}</td></tr>")

    fields = [
        ("Question", case.get("input")),
        ("Agent's answer", case.get("actualOutput")),
        ("Expected", case.get("expectedOutput")),
        ("Tools called", tool_names(case, "toolsCalled")),
        ("Tools expected", tool_names(case, "expectedTools")),
    ]
    body = "".join(f'<div class="muted">{label}</div><div class="text">{escape(str(value))}</div>'
                   for label, value in fields)
    css, label = ("pass", "PASS") if passed else ("fail", "FAIL")
    # Failed cases start expanded so problems are visible straight away
    return (f"<details{'' if passed else ' open'}>"
            f'<summary><span class="badge {css}">{label}</span> {escape(case["name"])}</summary>'
            f"<p></p>{body}<table><tr><th>Metric</th><th>Score</th><th>Threshold</th>"
            f"<th>Judge's reason</th></tr>{rows}</table></details>")


def main():
    # Filenames contain the timestamp, so sorting by name is oldest to newest
    runs = sorted(RESULTS.glob("test_run_*.json"))
    if not runs:
        raise SystemExit("No results found. Run: deepeval test run test_agent.py")

    cases = load(runs[-1])["testCases"]
    old_scores = {}
    if len(runs) > 1:
        old_scores = {(c["name"], m["name"]): m.get("score")
                      for c in load(runs[-2])["testCases"]
                      for m in c.get("metricsData") or []}

    # Failures first
    cases.sort(key=lambda c: (bool(c.get("success")), c["name"]))
    passed = sum(bool(c.get("success")) for c in cases)
    compared = f"Compared with {runs[-2].name}" if old_scores else "No earlier run to compare with"

    OUTPUT.write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>Eval report</title><style>{CSS}</style></head><body>"
        f'<h1>Agent eval report</h1><div class="muted">{runs[-1].name} · {compared}</div>'
        '<div class="stats">'
        f'<div class="stat">Pass rate<b>{passed / len(cases):.0%}</b></div>'
        f'<div class="stat">Passed<b class="pass">{passed}</b></div>'
        f'<div class="stat">Failed<b class="fail">{len(cases) - passed}</b></div></div>'
        '<p class="muted">Click a test case to see details.</p>'
        + "".join(render_case(c, old_scores) for c in cases)
        + "</body></html>",
        encoding="utf-8",
    )
    print(f"Report written to {OUTPUT}")
    webbrowser.open(OUTPUT.as_uri())


if __name__ == "__main__":
    main()
