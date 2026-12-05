"""Writes sql-nocache/: the BI queries with a cache-busting predicate on every scan of the fact table.

Each `sales s` gets `s.id <> :{$rand(-2000000000,-1)}`, always true (ids are positive) but a different bound value on
every execution, so a result cache keyed on statement + parameters can never hit; the expected results stay the same.
CTEs (WITH) are inlined as derived tables first: IRDB cannot bind parameters inside a CTE. A file in nocache-src/
replaces the original where plain inlining would make the query far more expensive (q10).

    python -I make_nocache.py
"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
NONCE = "s.id <> :{$rand(-2000000000,-1)}"
STOP = re.compile(r"\b(WHERE|GROUP\s+BY|ORDER\s+BY|HAVING|UNION|LIMIT)\b", re.I)


def bust(sql):
    out, pos = [], 0
    for m in re.finditer(r"\bsales s\b", sql):
        if m.start() < pos:
            continue
        depth, i = 0, m.end()
        while i < len(sql):                        # walk to this FROM's WHERE / end of clause at the same depth
            c = sql[i]
            if c == "(":
                depth += 1
            elif c == ")":
                if depth == 0:
                    break
                depth -= 1
            elif depth == 0:
                k = STOP.match(sql, i)
                if k and (i == 0 or not sql[i - 1].isalnum()):
                    break
            i += 1
        k = STOP.match(sql, i) if i < len(sql) else None
        out.append(sql[pos:i])
        if k and k.group(1).upper() == "WHERE":
            out.append(sql[i:k.end()] + " " + NONCE + " AND")
            pos = k.end()
        else:
            tail = out[-1].rstrip()
            out[-1] = tail + "\nWHERE " + NONCE + ("\n" if i < len(sql) and sql[i] != ")" else "")
            pos = i
    out.append(sql[pos:])
    return "".join(out)


def close_paren(sql, i):
    """Index of the ')' matching the '(' at sql[i]."""
    depth = 0
    for j in range(i, len(sql)):
        depth += {"(": 1, ")": -1}.get(sql[j], 0)
        if depth == 0:
            return j
    raise ValueError("unbalanced parentheses")


def inline_ctes(sql):
    """Rewrites `WITH a AS (...) SELECT ... FROM a x` as `SELECT ... FROM (...) x`. IRDB cannot bind parameters inside
    a CTE, and inlining also stops an engine from reusing one CTE result for both references, so every engine runs the
    same, cache-proof text."""
    m = re.match(r"\s*WITH\s+", sql, re.I)
    if not m:
        return sql
    ctes, pos = {}, m.end()
    while True:
        c = re.compile(r"(\w+)\s+AS\s*\(", re.I).match(sql, pos)
        end = close_paren(sql, c.end() - 1)
        ctes[c.group(1)] = sql[c.end():end].strip("\n")
        k = re.compile(r"\s*,\s*", re.I).match(sql, end + 1)
        if not k:
            break
        pos = k.end()
    body = sql[end + 1:].lstrip("\n")
    for name, sub in ctes.items():
        # FROM name alias / JOIN name alias / FROM name (alias defaults to the CTE name)
        ref = re.compile(r"\b(FROM|JOIN)\s+%s\b(\s+(?!ON\b|WHERE\b|JOIN\b|GROUP\b|ORDER\b|LEFT\b|INNER\b|CROSS\b)(\w+))?" % name, re.I)
        body = ref.sub(lambda r: "%s (\n%s\n) %s" % (r.group(1), sub, r.group(3) or name), body)
    assert not re.search(r"\bWITH\b", body, re.I), "nested WITH not supported"
    return body


os.makedirs(os.path.join(HERE, "sql-nocache"), exist_ok=True)
for f in sorted(os.listdir(os.path.join(HERE, "sql"))):
    if f.startswith(("q", "x", "p")):
        # nocache-src/<file> replaces a query whose mechanical CTE inlining would change its cost (see the file)
        over = os.path.join(HERE, "nocache-src", f)
        src = open(over if os.path.exists(over) else os.path.join(HERE, "sql", f), encoding="utf-8").read()
        src = inline_ctes(re.sub(r"(?m)^--.*\n", "", src))
        dst = bust(src)
        assert dst.count(":{$rand") == src.count("sales s"), f
        open(os.path.join(HERE, "sql-nocache", f), "w", encoding="utf-8", newline="\n").write(dst)

# sql-nocache-irdb/: the same, except queries IRDB cannot run with ANY bound parameter (server error "Trying to get
# Column ... from Table _tempx... which has been shredded", tried 2026-12-01 with the parameter inside the derived table,
# in its ON clause and in the outer WHERE). Those run as written, without cache busting; IRDB's subquery cache is off
# (irdb.ini nocache=true) and the cache-busting runs of 2026-11-30 showed no result caching in IRDB.
IRDB_PLAIN = {"q05_above_avg_customers.sql", "q09_store_month_stats.sql"}
os.makedirs(os.path.join(HERE, "sql-nocache-irdb"), exist_ok=True)
for f in sorted(os.listdir(os.path.join(HERE, "sql-nocache"))):
    src = os.path.join(HERE, "sql" if f in IRDB_PLAIN else "sql-nocache", f)
    open(os.path.join(HERE, "sql-nocache-irdb", f), "w", encoding="utf-8", newline="\n").write(open(src, encoding="utf-8").read())
print("sql-nocache and sql-nocache-irdb written (IRDB runs %s without cache busting)" % ", ".join(sorted(IRDB_PLAIN)))
