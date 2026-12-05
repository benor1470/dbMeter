"""Summarizes reports/bi/<engine>/ (written by run_load.ps1) into one side-by-side text report + results.json.

    python -I summarize.py [reports/bi]
"""
import json
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                                                           "reports", "bi")
ENGINES = [e for e in ("pg", "irdb", "ramsql") if os.path.isdir(os.path.join(ROOT, e))]


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def checks(engine):
    out = {}
    try:
        text = open(os.path.join(ROOT, engine, "checks.txt"), encoding="utf-8", errors="replace").read()
    except OSError:
        return out
    for m in re.finditer(r"^(PASS|FAIL)\s+(\S+)", text, re.M):
        out[m.group(2)] = m.group(1) == "PASS"
    return out


def run(engine, name):
    j = load(os.path.join(ROOT, engine, "runs", name, "local.json"))
    if not j:
        return None
    secs = max((j["measuredEnd"] - j["measuredStart"]) / 1000, 0.001)
    scen = {}
    for s, v in j["scenarios"].items():
        lat = v.get("latencyMicros", {})
        scen[s] = {"count": v["count"], "qps": v["count"] / secs, "errors": v["errors"], "wrong": v.get("wrong", 0),
                   "p50_ms": pct(lat, 50), "p99_ms": pct(lat, 99), "messages": list(v.get("errorMessages", {}))[:3]}
    tot = {k: sum(x[k] for x in scen.values()) for k in ("count", "errors", "wrong")}
    tot["qps"] = tot["count"] / secs
    return {"secs": secs, "threads": j["nodes"][0]["threads"], "scenarios": scen, "total": tot}


def pct(lat, p):
    """Percentile in ms from dbMeter's log-linear histogram JSON (same math as Histogram.percentile)."""
    if not lat or not lat.get("count"):
        return None
    sub = 1 << lat.get("subBits", 5)

    def bounds(i):
        if i < sub:
            return i, i
        shift = i // sub - 1
        return (i % sub + sub) << shift, ((i % sub + sub + 1) << shift) - 1

    rank = max(1, -(-p * lat["count"] // 100))
    seen = 0
    for i, c in sorted((int(k), v) for k, v in lat["buckets"].items()):
        seen += c
        if seen >= rank:
            lo, hi = bounds(i)
            return max(lat["min"], min(lat["max"], (lo + hi) // 2)) / 1000
    return lat["max"] / 1000


result = {"engines": ENGINES, "checks": {}, "bi": {}, "rw": {}}
for e in ENGINES:
    result["checks"][e] = checks(e)
    runs = sorted((d for d in os.listdir(os.path.join(ROOT, e, "runs")) if d.startswith("bi-")),
                  key=lambda d: int(d[3:])) if os.path.isdir(os.path.join(ROOT, e, "runs")) else []
    result["bi"][e] = {int(d[3:]): run(e, d) for d in runs}
    result["rw"][e] = run(e, "rw")

lines = []
names = sorted({k for c in result["checks"].values() for k in c})
lines.append("Correctness checks (vs Python oracle)")
lines.append("%-32s" % "check" + "".join("%9s" % e for e in ENGINES))
for n in names:
    lines.append("%-32s" % n + "".join("%9s" % {True: "PASS", False: "FAIL", None: "-"}[result["checks"][e].get(n)]
                                        for e in ENGINES))
lines.append("%-32s" % "passed" + "".join("%9s" % ("%d/%d" % (sum(result["checks"][e].values()),
                                                            len(result["checks"][e]))) for e in ENGINES))
lines.append("")
lines.append("BI mix: queries/s (wrong results / errors), every execution verified")
counts = sorted({n for e in ENGINES for n in result["bi"][e]})
lines.append("%-10s" % "clients" + "".join("%26s" % e for e in ENGINES))
for n in counts:
    row = "%-10s" % n
    for e in ENGINES:
        r = result["bi"][e].get(n)
        row += "%26s" % ("-" if not r else "%.1f q/s (%d / %d)" % (r["total"]["qps"], r["total"]["wrong"],
                                                                     r["total"]["errors"]))
    lines.append(row)
lines.append("")
top = max(counts) if counts else None
for n in [c for c in (32, top) if c in counts][:2]:
    lines.append("Per query at %d clients: queries/s | p50 ms" % n)
    qs = sorted({q for e in ENGINES for q in ((result["bi"][e].get(n) or {}).get("scenarios") or {})})
    lines.append("%-30s" % "query" + "".join("%24s" % e for e in ENGINES))
    for q in qs:
        row = "%-30s" % q
        for e in ENGINES:
            s = ((result["bi"][e].get(n) or {}).get("scenarios") or {}).get(q)
            row += "%24s" % ("-" if not s else "%.2f | %s%s" % (s["qps"], "-" if s["p50_ms"] is None else "%.0f" % s["p50_ms"],
                                                                 " W%d" % s["wrong"] if s["wrong"] else "")
                             + (" E%d" % s["errors"] if s and s["errors"] else ""))
        lines.append(row)
    lines.append("")
lines.append("Read/write invariant (transfers + audits; an audit must always see n=100, total unchanged)")
for e in ENGINES:
    r = result["rw"][e]
    if not r:
        lines.append("  %-8s not run" % e)
        continue
    t, a = r["scenarios"].get("rw_transfer", {}), r["scenarios"].get("rw_audit", {})
    lines.append("  %-8s transfers %.0f/s (errors %d), audits %.0f/s, wrong totals %d (errors %d)%s" % (
        e, t.get("qps", 0), t.get("errors", 0), a.get("qps", 0), a.get("wrong", 0), a.get("errors", 0),
        ("  first: " + "; ".join(t.get("messages", []) + a.get("messages", []))[:200]) if t.get("errors") or a.get("errors") or a.get("wrong") else ""))
text = "\n".join(lines)
print(text)
open(os.path.join(ROOT, "summary.txt"), "w", encoding="utf-8").write(text + "\n")
json.dump(result, open(os.path.join(ROOT, "results.json"), "w"), indent=1, default=str)
