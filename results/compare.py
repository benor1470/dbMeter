"""Compares one RAMSQL build with the PostgreSQL and IRDB baselines on the BI suite, from results/all_runs.csv and
results/all_checks.csv only (no report folders needed). Also shows the change from the previous RAMSQL build.

    python -I results/compare.py [--engine "RAMSQL 0.3.0-beta.4"] [--variant cacheproof|classic] [--dashboard DIR]

--engine    the RAMSQL build to feature (default: the newest RAMSQL with BI runs of this variant)
--variant   cacheproof (default; the mix since 2026-12-01) or classic (the earlier fixed-text mix)
--dashboard also write the dashboard's CSV files (bi_users, bi_queries, rw_invariant, checks) into DIR
Writes results/latest_comparison.md (or latest_comparison-<variant>.md) and prints it.
Per engine it uses the newest test session (one run_load.ps1 invocation), so baselines are re-used until they are
re-run; one-off experiment runs stay in the CSV but are not compared.
"""
import argparse
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--engine", default="")
ap.add_argument("--variant", default="cacheproof")
ap.add_argument("--dashboard", default="")
a = ap.parse_args()

rows = [r for r in csv.DictReader(open(os.path.join(HERE, "all_runs.csv"), encoding="utf-8"))
        if r["suite"] == "bi" and r["variant"] == a.variant]
checks = [r for r in csv.DictReader(open(os.path.join(HERE, "all_checks.csv"), encoding="utf-8"))] \
    if os.path.exists(os.path.join(HERE, "all_checks.csv")) else []

SESSION = re.compile(r"^(bi/[^/]+/\d{8}-\d{6}-[^/]+)/")          # run_load.ps1 layout: one folder per session
LEGACY = re.compile(r"^bi/([^/]+)/runs/(nc-)?(bi-\d+|rw)/")        # before 2026-12-01: main runs only


def session_of(run_file):
    m = SESSION.match(run_file)
    if m:
        return m.group(1)
    m = LEGACY.match(run_file)
    return "bi/%s/runs (%s)" % (m.group(1), "nocache" if m.group(2) else "main") if m else None


runs = {}  # run_file -> {"engine", "users", "started", "session", "scen": {name: row}}
for r in rows:
    ses = session_of(r["run_file"])
    if ses is None:
        continue  # one-off experiments (curve-*, rerun-*, ...) are in the CSV but not in comparisons
    x = runs.setdefault(r["run_file"], {"engine": r["engine"], "users": int(r["users"]), "started": r["started_utc"],
                                       "run": r["run_file"], "duration": r["duration_s"], "session": ses, "scen": {}})
    x["scen"][r["scenario"]] = r
BI_CORE = {"q01_region_quarter", "q16_store_drilldown"}  # a BI mix run has (at least) these
bi_runs = [x for x in runs.values() if BI_CORE <= set(x["scen"])]
rw_runs = [x for x in runs.values() if "rw_transfer" in x["scen"]]


def family(e):
    return "RAMSQL" if e.startswith("RAMSQL") else "PostgreSQL" if e.startswith("PostgreSQL") else e.split()[0]


def newest(xs):
    return max(xs, key=lambda x: x["started"]) if xs else None


# engines: the featured RAMSQL build, the RAMSQL build tested before it, and the newest engine of every other family
by_engine = {}
for x in bi_runs:
    by_engine.setdefault(x["engine"], []).append(x)
last_run = {e: max(x["started"] for x in xs) for e, xs in by_engine.items()}
ramsqls = sorted((e for e in by_engine if family(e) == "RAMSQL"), key=lambda e: last_run[e])
if not ramsqls:
    sys.exit("no RAMSQL BI runs with variant %s in all_runs.csv" % a.variant)
feat = a.engine or ramsqls[-1]
if feat not in by_engine:
    sys.exit("no BI runs of %r (variant %s); RAMSQL builds with runs: %s" % (feat, a.variant, ", ".join(ramsqls)))
prev = ([e for e in ramsqls if last_run[e] < last_run[feat]] or [None])[-1]
others = {}
for e in by_engine:
    if family(e) != "RAMSQL" and (family(e) not in others or last_run[e] > last_run[others[family(e)]]):
        others[family(e)] = e
cols = [feat] + [others[f] for f in ("PostgreSQL", "IRDB") if f in others] + \
       [others[f] for f in sorted(others) if f not in ("PostgreSQL", "IRDB")]

# per engine: its newest session (one run_load.ps1 invocation), and in it the newest run per user count
session = {e: max(xs, key=lambda x: x["started"])["session"] for e, xs in by_engine.items()}
latest = {}  # (engine, users) -> run
for e, xs in by_engine.items():
    xs = [x for x in xs if x["session"] == session[e]]
    for n in sorted({x["users"] for x in xs}):
        latest[(e, n)] = newest([x for x in xs if x["users"] == n])
users = sorted({n for (e, n) in latest if e == feat})


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def fmt(v, d=1):
    return "" if v is None else ("{:,.%df}" % d).format(v)


def ratio(a_, b_):
    if a_ is None or b_ in (None, 0):
        return ""
    r = a_ / b_
    return "%.1fx faster" % r if r >= 1 else "%.1fx slower" % (1 / r) if r > 0 else "0"


def pct_change(new, old):
    return "" if new is None or old in (None, 0) else "%+.0f%%" % (100 * (new - old) / old)


def tot(e, n, field):
    x = latest.get((e, n))
    return num(x["scen"]["TOTAL"][field]) if x and "TOTAL" in x["scen"] else None


def table(head, body):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" if i == 0 else "---:" for i in range(len(head))) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in body]
    return "\n".join(out)


# dataset tag of the sessions compared, e.g. bi-2M-sales -> "2M sales rows"
_ds = sorted({kv.split("=", 1)[1] for r in latest.values() for kv in r["scen"]["TOTAL"]["tags"].split(";")
              if kv.startswith("dataset=")})
datasets = ", ".join(re.sub(r"^bi-(.+)-sales$", lambda m: m.group(1) + " sales rows", d) for d in _ds) or "2M sales rows"

md = ["# %s vs %s" % (feat, " / ".join(cols[1:]) or "(no baselines)"),
      "",
      "BI suite, %s mix, %s. Newest test session per engine. Generated from results/all_runs.csv." % (a.variant, datasets),
      ""]
md.append("Sessions used: " + "; ".join("%s %s (`%s`)" % (e, min(latest[(e, n)]["started"] for n in users if (e, n) in latest)[:10], session[e])
                                       for e in cols if any((e, n) in latest for n in users)))
for e in cols:
    nb = sorted({kv.split("=", 1)[1] for n in users if (e, n) in latest
                 for kv in latest[(e, n)]["scen"]["TOTAL"]["tags"].split(";") if kv.startswith("not_busted=")})
    if nb:
        md += ["", "Note: %s ran %s without cache busting (it fails them with any bound parameter); its subquery cache is "
                   "off (nocache=true)." % (e, ", ".join(nb))]
if len(cols) == 1:
    md += ["", "**No PostgreSQL/IRDB baseline for this variant yet: run examples/bi/run_baselines.ps1.**"]

md += ["", "## Throughput (queries/s, all users together)", ""]
head = ["users"] + cols + ["%s vs %s" % (family(feat), family(e)) for e in cols[1:]]
md.append(table(head, [[n] + [fmt(tot(e, n, "qps")) for e in cols] + [ratio(tot(feat, n, "qps"), tot(e, n, "qps")) for e in cols[1:]]
                       for n in users]))

md += ["", "## Latency per query execution (ms): p50 / p95", ""]
md.append(table(["users"] + cols, [[n] + ["%s / %s" % (fmt(tot(e, n, "p50_ms")), fmt(tot(e, n, "p95_ms"))) if (e, n) in latest else ""
                                          for e in cols] for n in users]))

md += ["", "## Correctness", "", "Every execution in the mix is checked against the expected answer.", ""]
body = []
for e in cols:
    xs = [latest[(e, n)] for n in users if (e, n) in latest]
    t = [x["scen"]["TOTAL"] for x in xs if "TOTAL" in x["scen"]]
    ch = [c for c in checks if c["engine"] == e]
    last_chk = max((c["checked_utc"] for c in ch), default="")
    ch = [c for c in ch if c["checked_utc"] == last_chk]
    fails = [c["check"] for c in ch if c["result"] != "PASS"]
    body.append([e, fmt(sum(num(r["executions"]) or 0 for r in t), 0), fmt(sum(num(r["verified"]) or 0 for r in t), 0),
                 fmt(sum(num(r["wrong"]) or 0 for r in t), 0), fmt(sum(num(r["errors"]) or 0 for r in t), 0),
                 ("%d/%d passed" % (len(ch) - len(fails), len(ch)) + (" (failed: %s)" % ", ".join(fails) if fails else "")) if ch else "not run"])
md.append(table(["engine", "executions", "verified", "wrong", "errors", "checks"], body))
errs = []
for e in cols:
    for n in users:
        x = latest.get((e, n))
        for s, r in sorted((x or {"scen": {}})["scen"].items()):
            if s != "TOTAL" and r["first_error"]:
                errs.append("- %s, %d users, %s: %s errors, e.g. `%s`" % (e, n, s, r["errors"], r["first_error"][:160]))
if errs:
    md += ["", "Errors:", ""] + errs[:20] + (["- ... %d more" % (len(errs) - 20)] if len(errs) > 20 else [])

nq = 32 if 32 in users else users[-1]
md += ["", "## Per query at %d users: p50 ms (queries/s)" % nq, ""]
scen = sorted({s for e in cols for s in (latest.get((e, nq)) or {"scen": {}})["scen"] if s != "TOTAL"})


def cell(e, n, s, f):
    x = latest.get((e, n))
    return num(x["scen"][s][f]) if x and s in x["scen"] else None


md.append(table(["query"] + cols + ["%s vs %s (p50)" % (family(feat), family(e)) for e in cols[1:]],
                [[s] + ["%s (%s)" % (fmt(cell(e, nq, s, "p50_ms")), fmt(cell(e, nq, s, "qps"), 2)) if cell(e, nq, s, "p50_ms") is not None else ""
                        for e in cols] + [ratio(cell(e, nq, s, "p50_ms"), cell(feat, nq, s, "p50_ms")) for e in cols[1:]] for s in scen]))
md += ["", "Faster/slower = %s compared with that engine." % feat]

if prev:
    md += ["", "## Change from the previous RAMSQL build (%s)" % prev, ""]
    md.append(table(["users", "queries/s before", "queries/s now", "change", "p50 before", "p50 now", "wrong now", "errors now"],
                    [[n, fmt(tot(prev, n, "qps")), fmt(tot(feat, n, "qps")), pct_change(tot(feat, n, "qps"), tot(prev, n, "qps")),
                      fmt(tot(prev, n, "p50_ms")), fmt(tot(feat, n, "p50_ms")), fmt(tot(feat, n, "wrong"), 0), fmt(tot(feat, n, "errors"), 0)]
                     for n in users]))
    moved = []
    for s in scen:
        o, w = cell(prev, nq, s, "p50_ms"), cell(feat, nq, s, "p50_ms")
        if o and w and (w / o > 1.25 or w / o < 0.8):
            moved.append("- %s: p50 %s -> %s ms (%s)" % (s, fmt(o), fmt(w), pct_change(w, o)))
    md += ["", "Queries whose p50 at %d users moved by more than 20%%:" % nq, ""] + (moved or ["- none"])

rw = {}
for e in cols:  # the read/write run of the same session, else the newest one
    xs = [x for x in rw_runs if x["engine"] == e]
    rw[e] = newest([x for x in xs if x["session"] == session[e]]) or newest(xs)
rw_rows = []
for e in cols:
    x = rw.get(e)
    if not x:
        continue
    t, au = x["scen"]["rw_transfer"], x["scen"].get("rw_audit", {})
    ex, er = num(t["executions"]) or 0, num(t["errors"]) or 0
    rw_rows.append([e, x["users"], fmt(num(t["qps"]), 0), fmt(er, 0), "%.1f%%" % (100 * er / max(1, ex + er)),
                    fmt(num(au.get("qps")), 0), fmt(num(au.get("verified")), 0), fmt(num(au.get("wrong")), 0),
                    (t["first_error"] or "")[:100]])
if rw_rows:
    md += ["", "## Read/write isolation (transfers must never change the audited total)", ""]
    md.append(table(["engine", "clients", "transfers/s", "transfer errors", "error %", "audits/s", "audits verified", "wrong totals", "first error"], rw_rows))

text = "\n".join(md) + "\n"
out = os.path.join(HERE, "latest_comparison.md" if a.variant == "cacheproof" else "latest_comparison-%s.md" % a.variant)
open(out, "w", encoding="utf-8", newline="\n").write(text)
sys.stdout.reconfigure(encoding="utf-8")
print(text)
print("written:", out)

if a.dashboard:
    os.makedirs(a.dashboard, exist_ok=True)

    def write(name, header, data):
        with open(os.path.join(a.dashboard, name), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(data)
        print("dashboard:", name, len(data))

    bu, bq = [], []
    for e in cols:
        for n in users:
            x = latest.get((e, n))
            if not x:
                continue
            t = x["scen"]["TOTAL"]
            bu.append([e, n, "main", x["run"], round(float(x["duration"])), t["executions"], t["qps"], t["verified"], t["wrong"], t["errors"]])
            for s, r in sorted(x["scen"].items()):
                if s != "TOTAL":
                    bq.append([e, n, s, r["qps"], r["p50_ms"], r["p99_ms"], r["wrong"], r["errors"]])
    write("bi_users.csv", ["engine", "users", "kind", "run", "seconds", "executions", "qps", "verified", "wrong", "errors"], bu)
    write("bi_queries.csv", ["engine", "users", "query", "qps", "p50_ms", "p99_ms", "wrong", "errors"], bq)
    write("rw_invariant.csv", ["engine", "clients", "transfers_per_s", "transfer_errors", "transfer_error_pct", "audits_per_s",
                               "audits_verified", "wrong_totals", "first_error"],
          [[r[0], r[1], r[2].replace(",", ""), r[3].replace(",", ""), r[4].rstrip("%"), r[5].replace(",", ""), r[6].replace(",", ""),
            r[7].replace(",", ""), r[8]] for r in rw_rows])
    ck = []
    for e in cols:
        ch = [c for c in checks if c["engine"] == e]
        last_chk = max((c["checked_utc"] for c in ch), default="")
        ck += [[e, c["check"], c["result"]] for c in ch if c["checked_utc"] == last_chk]
    write("checks.csv", ["engine", "check", "result"], ck)
