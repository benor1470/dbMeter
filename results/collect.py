"""Collects every dbMeter run report under reports/ into results/all_runs.csv: one row per run and scenario, plus a
TOTAL row per run; and every check log (checks.txt next to reports) into results/all_checks.csv. Re-run it after every test; rows already in the CSV are kept, even if their report folder is
deleted later, so the CSV is the permanent record across database versions.

    python -I results/collect.py [reports_dir]

Key: run_file (the report's path under reports/). A report that changed since it was collected replaces its rows.
"""
import csv
import glob
import json
import os
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
REPORTS = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "reports"))
OUT = os.path.join(HERE, "all_runs.csv")
COLS = ["run_file", "suite", "run_id", "variant", "tags", "started_utc", "engine", "engine_product", "engine_version",
        "jdbc_url", "host", "cpus", "users", "duration_s", "scenario", "executions", "qps", "rows_fetched",
        "avg_ms", "p50_ms", "p95_ms", "p99_ms", "max_ms", "verified", "wrong", "errors", "first_error"]


def pct(h, p):
    """Percentile in ms from dbMeter's log-linear histogram JSON (same math as Histogram.percentile)."""
    if not h or not h.get("count"):
        return ""
    sub = 1 << h.get("subBits", 5)
    rank = max(1, -(-p * h["count"] // 100))
    seen = 0
    for i, c in sorted((int(k), v) for k, v in h["buckets"].items()):
        seen += c
        if seen >= rank:
            if i < sub:
                lo = hi = i
            else:
                sh = i // sub - 1
                lo, hi = (i % sub + sub) << sh, ((i % sub + sub + 1) << sh) - 1
            return round(max(h["min"], min(h["max"], (lo + hi) // 2)) / 1000, 3)
    return round(h["max"] / 1000, 3)


def merge_hist(hs):
    out = {"subBits": 5, "count": 0, "sum": 0, "min": None, "max": 0, "buckets": {}}
    for h in hs:
        if not h or not h.get("count"):
            continue
        out["count"] += h["count"]
        out["sum"] += h["sum"]
        out["min"] = h["min"] if out["min"] is None else min(out["min"], h["min"])
        out["max"] = max(out["max"], h["max"])
        for k, v in h["buckets"].items():
            out["buckets"][k] = out["buckets"].get(k, 0) + v
    return out


def engine_name(db):
    if db.get("label"):
        return db["label"]
    url = db.get("url", "")
    if ":5433/" in url:  # RAMSQL speaks the PostgreSQL protocol and reports a PostgreSQL version
        return "RAMSQL (unlabelled build)"
    if db.get("product", "").startswith("InMemory.Net IRDB"):
        return "IRDB"
    return ("%s %s" % (db.get("product", "?"), db.get("productVersion", ""))).strip()


def variant(tags, run_id):
    """cacheproof (default mix since 2026-12-01), nocache (the first cache-busting experiments) or classic."""
    v = tags.get("variant") or ("nocache" if run_id.lower().startswith("nc-") or "nocache" in run_id.lower() else "classic")
    return "classic" if v == "default" else v


def verified_of(name, v, suite):
    if "verified" in v:
        return v["verified"]
    # reports from before the 'verified' field: only the BI suite had expected results (all but q16, plus rw_audit)
    if "wrong" in v and suite == "bi" and ((name.startswith("q") and name != "q16_store_drilldown") or name == "rw_audit"):
        return v["count"]
    return 0 if "wrong" in v else ""


def rows_for(path):
    j = json.load(open(path, encoding="utf-8"))
    rel = os.path.relpath(path, REPORTS).replace("\\", "/")
    db, node = j.get("database", {}), (j.get("nodes") or [{}])[0]
    secs = max((j["measuredEnd"] - j["measuredStart"]) / 1000, 0.001)
    base = {"run_file": rel, "suite": rel.split("/")[0], "run_id": j.get("runId", ""),
            "variant": variant(j.get("tags") or {}, j.get("runId", "")),
            "tags": ";".join("%s=%s" % kv for kv in sorted((j.get("tags") or {}).items())),
            "started_utc": datetime.fromtimestamp(j["measuredStart"] / 1000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "engine": engine_name(db), "engine_product": db.get("product", ""), "engine_version": db.get("productVersion", ""),
            "jdbc_url": db.get("url", ""), "host": node.get("host", ""), "cpus": node.get("cpus", ""),
            "users": sum(n.get("threads", 0) for n in j.get("nodes", [])), "duration_s": round(secs, 1)}
    out, scen = [], j.get("scenarios", {})
    for name, v in list(scen.items()) + [("TOTAL", None)]:
        if v is None:
            if len(scen) < 2:
                continue
            v = {"count": sum(x["count"] for x in scen.values()), "errors": sum(x["errors"] for x in scen.values()),
                 "wrong": sum(x.get("wrong", 0) for x in scen.values()), "rows": sum(x.get("rows", 0) for x in scen.values()),
                 "latencyMicros": merge_hist(x.get("latencyMicros") for x in scen.values()), "errorMessages": {}}
            ver = sum(r["verified"] for r in out if r["verified"] != "") if any(r["verified"] != "" for r in out) else ""
        else:
            ver = verified_of(name, v, base["suite"])
        h = v.get("latencyMicros") or {}
        msgs = list((v.get("errorMessages") or {}).keys())
        out.append(dict(base, scenario=name, executions=v["count"], qps=round(v["count"] / secs, 3), rows_fetched=v.get("rows", ""),
                        avg_ms=round(h["sum"] / h["count"] / 1000, 3) if h.get("count") else "",
                        p50_ms=pct(h, 50), p95_ms=pct(h, 95), p99_ms=pct(h, 99),
                        max_ms=round(h["max"] / 1000, 3) if h.get("count") else "",
                        # 'wrong' only exists in reports written after per-execution verification was added
                        verified=ver,
                        wrong=v.get("wrong", ""), errors=v["errors"], first_error=(msgs[0][:200] if msgs else "")))
    return out


def merge_into(path, cols, found, key, order):
    """Old rows stay (the CSV outlives report folders); rows of a source that was found again are replaced."""
    existing = {}
    if os.path.exists(path):
        for r in csv.DictReader(open(path, encoding="utf-8", newline="")):
            existing.setdefault(r[key], []).append(r)
    added = sum(1 for k in found if k not in existing)
    existing.update(found)
    rows = sorted((r for rs in existing.values() for r in rs), key=order)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print("%s: %d sources (%d new), %d rows" % (path, len(existing), added, len(rows)))


found, reports_at = {}, []
for f in sorted(glob.glob(os.path.join(REPORTS, "**", "*.json"), recursive=True)):
    try:
        j = json.load(open(f, encoding="utf-8"))
    except (OSError, ValueError):
        continue
    if isinstance(j, dict) and j.get("dbmeterReport") and "scenarios" in j and "measuredStart" in j:
        rows = rows_for(f)
        found[rows[0]["run_file"] if rows else f] = rows
        if rows:
            reports_at.append((os.path.dirname(f), j["measuredStart"] / 1000, rows[0]))
merge_into(OUT, COLS, found, "run_file", lambda r: (r["started_utc"], r["run_file"], r["scenario"] == "TOTAL", r["scenario"]))

# check logs: the engine is taken from the report in the same folder tree that ran closest in time to the checks
CHECK_COLS = ["check_file", "checked_utc", "engine", "check", "result", "ms"]
checks = {}
for f in sorted(glob.glob(os.path.join(REPORTS, "**", "checks.txt"), recursive=True)):
    d = os.path.dirname(f)
    mtime = os.path.getmtime(f)
    near = [(abs(t - mtime), r) for k, t, r in reports_at if k == d or k.startswith(d + os.sep)]
    if not near:
        continue
    ref = min(near, key=lambda x: x[0])[1]
    rel = os.path.relpath(f, REPORTS).replace("\\", "/")
    when = datetime.fromtimestamp(mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = []
    for line in open(f, encoding="utf-8", errors="replace"):
        p = line.split()
        if len(p) >= 2 and p[0] in ("PASS", "FAIL"):
            ms = p[2] if len(p) >= 4 and p[3] == "ms" else ""
            rows.append({"check_file": rel, "checked_utc": when, "engine": ref["engine"],
                         "check": p[1], "result": p[0], "ms": ms})
    if rows:
        checks[rel] = rows
merge_into(os.path.join(HERE, "all_checks.csv"), CHECK_COLS, checks, "check_file",
           lambda r: (r["checked_utc"], r["check_file"], r["check"]))
