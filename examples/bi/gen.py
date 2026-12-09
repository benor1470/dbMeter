"""BI workload: a deterministic retail star schema, loaded identically into every engine, plus independently
computed expected results for every query.

    python -I gen.py [sales_rows]          (default 2,000,000)

Writes:
  ../../build/bi/<table>.csv      the data, loaded as-is into PostgreSQL, RAMSQL and (via PostgreSQL) IRDB
  ../../build/bi/sales_<k>.csv    sales split in 1M-row chunks (RAMSQL: one transaction writes <= ~1M rows)
  expected/*.csv                  every query's result, computed here in plain Python (not copied from a database)
  data/transfers.csv              parameters of the read/write invariant test

Every value is integer or text, so all engines must return exactly the same digits. Queries avoid features that
not every engine has (ROLLUP, DATE literals, to_char, NULLS LAST, windows over CTE columns, AVG in output).
"""
import csv
import os
import random
import sys
from datetime import date, timedelta

N = int(sys.argv[1]) if len(sys.argv) > 1 else 2_000_000
HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.normpath(os.path.join(HERE, "..", "..", "build", "bi"))
EXPECTED = os.path.join(HERE, "expected")
DATA = os.path.join(HERE, "data")
P = 2147483647  # prime modulus of the per-column hashes
CHUNK = 1_000_000

REGIONS = ["North", "South", "East", "West", "Central", "Islands"]
SIZES = ["S", "M", "L"]
DEPTS = ["Grocery", "Electronics", "Apparel", "Home"]
SEGMENTS = ["Consumer", "Corporate", "Home Office", "Small Business"]
COUNTRIES = ["Brazil", "Canada", "China", "France", "Germany", "India", "Israel", "Italy", "Japan", "Mexico",
             "Spain", "UK"]
N_STORES, N_CATS, N_PRODUCTS, N_CUSTOMERS, N_DAYS, N_ACCOUNTS = 300, 24, 2000, 100_000, 730, 100
ACCOUNT_BALANCE = 1_000_000

# ---- dimensions --------------------------------------------------------------------------------------------
regions = [(r + 1, REGIONS[r]) for r in range(len(REGIONS))]
region_name = {i: n for i, n in regions}
stores = [(s, (s * 7) % 6 + 1, "Store %03d" % s, SIZES[s % 3]) for s in range(1, N_STORES + 1)]
store_region = {s[0]: s[1] for s in stores}
categories = [(c, "Category %02d" % c, DEPTS[c % 4]) for c in range(1, N_CATS + 1)]
cat_name = {c[0]: c[1] for c in categories}
cat_dept = {c[0]: c[2] for c in categories}
products = []
for p in range(1, N_PRODUCTS + 1):
    price = 100 + (p * 7919) % 20000
    products.append((p, (p * 13) % N_CATS + 1, "Brand %02d" % (p % 40 + 1), price, price * (40 + p % 30) // 100,
                     2018 + p % 9))
prod_cat = {p[0]: p[1] for p in products}
prod_brand = {p[0]: p[2] for p in products}
prod_price = {p[0]: p[3] for p in products}
prod_cost = {p[0]: p[4] for p in products}
customers = [(c, SEGMENTS[c % 4], COUNTRIES[(c // 4 * 5) % 12], 2015 + (c * 17) % 12) for c in range(1, N_CUSTOMERS + 1)]
cust_seg = {c[0]: c[1] for c in customers}
cust_country = {c[0]: c[2] for c in customers}
cust_signup = {c[0]: c[3] for c in customers}
days = []
for d in range(N_DAYS):
    dt = date(2025, 1, 1) + timedelta(days=d)
    dow = dt.isoweekday()
    days.append((dt.year * 10000 + dt.month * 100 + dt.day, dt.year, (dt.month - 1) // 3 + 1, dt.month, dow,
                 1 if dow >= 6 else 0))
day_keys = [d[0] for d in days]
day_yr = {d[0]: d[1] for d in days}
day_qtr = {d[0]: d[2] for d in days}
day_mon = {d[0]: d[3] for d in days}
day_wkend = {d[0]: d[5] for d in days}

# ---- facts ---------------------------------------------------------------------------------------------------
S_DATE, S_STORE, S_PROD, S_CUST, S_QTY, S_DISC, S_AMT, S_COST = ([0] * N for _ in range(8))
for k in range(N):
    i = k + 1
    p = (i * 1103515245) % P % N_PRODUCTS + 1
    q = (i * 1226874159) % P % 7 + 1
    disc = (i * 630360016) % P % 6 * 5
    S_DATE[k] = day_keys[(i * 1583458089) % P % N_DAYS]
    S_STORE[k] = (i * 950706376) % P % N_STORES + 1
    S_PROD[k] = p
    S_CUST[k] = (i * 742938285) % P % N_CUSTOMERS + 1
    S_QTY[k] = q
    S_DISC[k] = disc
    S_AMT[k] = q * prod_price[p] * (100 - disc) // 100
    S_COST[k] = q * prod_cost[p]
ALL = range(N)


def write(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        if header:
            w.writerow(header)
        w.writerows(rows)


def expect(name, header, rows):
    write(os.path.join(EXPECTED, name + ".csv"), header, rows)
    print("  %-28s %5d row(s)" % (name, len(rows)))


print("writing %s ..." % BUILD)
write(os.path.join(BUILD, "regions.csv"), None, regions)
write(os.path.join(BUILD, "stores.csv"), None, stores)
write(os.path.join(BUILD, "categories.csv"), None, categories)
write(os.path.join(BUILD, "products.csv"), None, products)
write(os.path.join(BUILD, "customers.csv"), None, customers)
write(os.path.join(BUILD, "days.csv"), None, days)
write(os.path.join(BUILD, "accounts.csv"), None, [(a, ACCOUNT_BALANCE) for a in range(1, N_ACCOUNTS + 1)])
sales_rows = lambda lo, hi: ((k + 1, S_DATE[k], S_STORE[k], S_PROD[k], S_CUST[k], S_QTY[k], S_DISC[k], S_AMT[k],
                              S_COST[k]) for k in range(lo, hi))
write(os.path.join(BUILD, "sales.csv"), None, sales_rows(0, N))
for c, lo in enumerate(range(0, N, CHUNK)):
    write(os.path.join(BUILD, "sales_%d.csv" % c), None, sales_rows(lo, min(lo + CHUNK, N)))

# ---- fingerprints: prove every engine holds exactly this data -----------------------------------------------
print("expected results:")
# split in two: RAMSQL allows at most 9 entries in a SELECT list (build option -Dcolumns)
expect("f_sales", ["row_count", "sum_id", "sum_date_key", "sum_store", "sum_product"],
       [[N, N * (N + 1) // 2, sum(S_DATE), sum(S_STORE), sum(S_PROD)]])
expect("f_sales2", ["sum_customer", "sum_qty", "sum_disc", "sum_amount", "sum_cost"],
       [[sum(S_CUST), sum(S_QTY), sum(S_DISC), sum(S_AMT), sum(S_COST)]])
expect("f_dims", ["tbl", "row_count", "sum_id", "distinct_text", "min_text", "max_text"], [
    ["categories", N_CATS, sum(range(N_CATS + 1)), len(set(DEPTS)), min(DEPTS), max(DEPTS)],
    ["customers", N_CUSTOMERS, sum(range(N_CUSTOMERS + 1)), len(COUNTRIES), min(COUNTRIES), max(COUNTRIES)],
    ["products", N_PRODUCTS, sum(range(N_PRODUCTS + 1)), 40, "Brand 01", "Brand 40"],
    ["regions", len(REGIONS), sum(range(len(REGIONS) + 1)), len(REGIONS), min(REGIONS), max(REGIONS)],
    ["stores", N_STORES, sum(range(N_STORES + 1)), len(SIZES), min(SIZES), max(SIZES)],
])
expect("f_dim_sums", ["store_regions", "product_cats", "prices", "costs", "launch_years", "signup_years",
                      "day_yrs", "day_qtrs", "day_mons", "day_dows", "weekend_days"],
       [[sum(s[1] for s in stores), sum(p[1] for p in products), sum(p[3] for p in products),
         sum(p[4] for p in products), sum(p[5] for p in products), sum(c[3] for c in customers),
         sum(d[1] for d in days), sum(d[2] for d in days), sum(d[3] for d in days), sum(d[4] for d in days),
         sum(d[5] for d in days)]])
expect("f_days", ["row_count", "sum_date_key", "min_date_key", "max_date_key"], [[N_DAYS, sum(day_keys), min(day_keys), max(day_keys)]])
expect("accounts", ["n", "balance_total"], [[N_ACCOUNTS, N_ACCOUNTS * ACCOUNT_BALANCE]])


def group(keyf, init, add):
    out = {}
    for k in ALL:
        g = keyf(k)
        acc = out.get(g)
        if acc is None:
            acc = out[g] = init()
        add(acc, k)
    return out


# q01: region x year x quarter, many aggregates
def add01(a, k):
    a[0] += 1; a[1] += S_QTY[k]; a[2] += S_AMT[k]; a[3] += S_AMT[k] - S_COST[k]
    a[4] = min(a[4], S_AMT[k]); a[5] = max(a[5], S_AMT[k])
g = group(lambda k: (region_name[store_region[S_STORE[k]]], day_yr[S_DATE[k]], day_qtr[S_DATE[k]]),
          lambda: [0, 0, 0, 0, 1 << 62, -1], add01)
expect("q01_region_quarter", ["region", "yr", "qtr", "sales", "units", "revenue_cents", "margin_cents", "min_sale",
                              "max_sale"], [list(key) + v for key, v in sorted(g.items())])

# q02: 2026 quarterly pivot per category (conditional aggregation)
def add02(a, k):
    a[day_qtr[S_DATE[k]] - 1] += S_AMT[k]; a[4] += S_AMT[k]; a[5].add(S_CUST[k])
g = group(lambda k: prod_cat[S_PROD[k]] if day_yr[S_DATE[k]] == 2026 else None,
          lambda: [0, 0, 0, 0, 0, set()], add02)
g.pop(None, None)
expect("q02_category_pivot", ["category", "dept", "q1_cents", "q2_cents", "q3_cents", "q4_cents", "total_cents",
                              "customers"],
       [[cat_name[c], cat_dept[c]] + v[:5] + [len(v[5])] for c, v in sorted(g.items(), key=lambda e: cat_name[e[0]])])

# q03: top 25 products by revenue, HAVING, COUNT(DISTINCT)
def add03(a, k):
    a[0] += 1; a[1] += S_QTY[k]; a[2] += S_AMT[k]; a[3].add(S_CUST[k]); a[4].add(S_STORE[k])
g = group(lambda k: S_PROD[k], lambda: [0, 0, 0, set(), set()], add03)
top = sorted(((p, v) for p, v in g.items() if v[0] >= 900), key=lambda e: (-e[1][2], e[0]))[:25]
expect("q03_top_products", ["product_id", "brand", "category", "sales", "units", "revenue_cents", "customers",
                            "stores"],
       [[p, prod_brand[p], cat_name[prod_cat[p]], v[0], v[1], v[2], len(v[3]), len(v[4])] for p, v in top])

# q04: segment x country x discount band (GROUP BY a CASE expression)
band = lambda d: "none" if d == 0 else ("low" if d <= 10 else "high")
def add04(a, k):
    a[0] += 1; a[1] += S_AMT[k]; a[2] += S_QTY[k]
g = group(lambda k: (cust_seg[S_CUST[k]], cust_country[S_CUST[k]], band(S_DISC[k])), lambda: [0, 0, 0], add04)
expect("q04_segment_country_discount", ["segment", "country", "discount_band", "sales", "revenue_cents", "units"],
       [list(key) + v for key, v in sorted(g.items())])

# q05: customers above the average customer total (scalar subquery over a CTE), per segment
tot = {}
for k in ALL:
    tot[S_CUST[k]] = tot.get(S_CUST[k], 0) + S_AMT[k]
n_cust, sum_tot = len(tot), sum(tot.values())
assert all(t * n_cust != sum_tot for t in tot.values())  # nobody sits exactly on the average
out = {}
for c, t in tot.items():
    if t * n_cust > sum_tot:
        a = out.setdefault(cust_seg[c], [0, 0, 0])
        a[0] += 1; a[1] += t; a[2] = max(a[2], t)
expect("q05_above_avg_customers", ["segment", "customers", "revenue_cents", "top_total"],
       [[s] + v for s, v in sorted(out.items())])

# q06: nested IN subqueries
elec = {p for p in prod_cat if cat_dept[prod_cat[p]] == "Electronics"}
def add06(a, k):
    a[0] += 1; a[1] += S_AMT[k]
g = group(lambda k: region_name[store_region[S_STORE[k]]]
          if S_PROD[k] in elec and cust_signup[S_CUST[k]] >= 2022 else None, lambda: [0, 0], add06)
g.pop(None, None)
expect("q06_nested_in", ["region", "sales", "revenue_cents"], [[r] + v for r, v in sorted(g.items())])

# q07 (IN / NOT IN) and x07 (correlated EXISTS / NOT EXISTS): churn: bought in 2025, nothing in 2026 Q4
b25, b26q4 = set(), set()
for k in ALL:
    if S_DATE[k] <= 20251231:
        b25.add(S_CUST[k])
    elif S_DATE[k] >= 20261001:
        b26q4.add(S_CUST[k])
out = {}
for c in b25 - b26q4:
    key = (cust_seg[c], cust_country[c])
    out[key] = out.get(key, 0) + 1
expect("q07_churn_exists", ["segment", "country", "churned"], [list(k) + [v] for k, v in sorted(out.items())])

# q08 and x08: CROSS JOIN regions x categories, LEFT JOIN one day's 7-unit 25%-discount sales (empty cells -> 0)
cell = {}
for k in ALL:
    if S_DATE[k] == 20261224 and S_DISC[k] == 25 and S_QTY[k] == 7:
        key = (store_region[S_STORE[k]], prod_cat[S_PROD[k]])
        a = cell.setdefault(key, [0, 0])
        a[0] += 1; a[1] += S_AMT[k]
rows = [[region_name[r], cat_name[c]] + cell.get((r, c), [0, 0]) for r, _ in regions for c, _, _ in categories]
assert any(r[2] > 0 for r in rows)
if not any(r[2] == 0 for r in rows):
    # From roughly 20M rows every cell of that day has such a sale: q08 then no longer exercises empty cells.
    print('note: q08 grid has no empty cell at this size; its LEFT JOIN check covers filled cells only')
expect("q08_cross_join_grid", ["region", "category", "sales", "revenue_cents"], sorted(rows))

# q09: aggregate of aggregates via a CTE (store-months per region)
sm = {}
for k in ALL:
    key = (S_STORE[k], day_yr[S_DATE[k]], day_mon[S_DATE[k]])
    sm[key] = sm.get(key, 0) + S_AMT[k]
out = {}
for (s, _, _), rev in sm.items():
    a = out.setdefault(region_name[store_region[s]], [0, 1 << 62, -1, 0, 0])
    a[0] += 1; a[1] = min(a[1], rev); a[2] = max(a[2], rev); a[3] += rev; a[4] += 1 if rev >= 10_000_000 else 0
expect("q09_store_month_stats", ["region", "store_months", "min_month", "max_month", "revenue_cents",
                                 "strong_months"], [[r] + v for r, v in sorted(out.items())])

# q10: correlated scalar subquery: best store per region
ss = {}
for k in ALL:
    ss[S_STORE[k]] = ss.get(S_STORE[k], 0) + S_AMT[k]
rows = []
for r, name in regions:
    best = max(v for s, v in ss.items() if store_region[s] == r)
    winners = [s for s, v in ss.items() if store_region[s] == r and v == best]
    assert len(winners) == 1
    rows.append([name, winners[0], best])
expect("q10_best_store", ["region", "store_id", "revenue_cents"], sorted(rows))

# q11: RANK() within category over aggregated revenue, top 3
pr = {}
for k in ALL:
    pr[S_PROD[k]] = pr.get(S_PROD[k], 0) + S_AMT[k]
rows = []
for c, name, _ in categories:
    ranked = sorted(((v, p) for p, v in pr.items() if prod_cat[p] == c), key=lambda e: (-e[0], e[1]))
    assert len({v for v, _ in ranked[:4]}) == 4  # no ties that would change RANK()
    rows += [[name, p, v, i + 1] for i, (v, p) in enumerate(ranked[:3])]
expect("q11_rank_in_category", ["category", "product_id", "revenue_cents", "rnk"], sorted(rows, key=lambda r: (r[0], r[3])))

# q12: year over year per category (two derived tables joined)
yy = {}
for k in ALL:
    a = yy.setdefault(prod_cat[S_PROD[k]], [0, 0])
    a[0 if S_DATE[k] < 20260101 else 1] += S_AMT[k]
expect("q12_yoy_category", ["category", "rev_2025", "rev_2026", "change_cents"],
       sorted([cat_name[c], a, b, b - a] for c, (a, b) in yy.items()))

# q13: monthly COUNT(DISTINCT)s
def add13(a, k):
    a[0] += 1; a[1].add(S_CUST[k]); a[2].add(S_PROD[k]); a[3].add(S_STORE[k])
g = group(lambda k: (day_yr[S_DATE[k]], day_mon[S_DATE[k]]), lambda: [0, set(), set(), set()], add13)
expect("q13_monthly_active", ["yr", "mon", "sales", "active_customers", "products_sold", "stores"],
       [list(key) + [v[0], len(v[1]), len(v[2]), len(v[3])] for key, v in sorted(g.items())])

# q14: brand x weekend with HAVING
def add14(a, k):
    a[0] += 1; a[1] += S_QTY[k]; a[2] += S_AMT[k]; a[3] += S_AMT[k] - S_COST[k]; a[4] = max(a[4], S_QTY[k])
g = group(lambda k: (prod_brand[S_PROD[k]], day_wkend[S_DATE[k]]), lambda: [0, 0, 0, 0, 0], add14)
expect("q14_brand_weekend", ["brand", "is_weekend", "sales", "units", "revenue_cents", "margin_cents", "max_qty"],
       [list(key) + v for key, v in sorted(g.items()) if v[2] > 0])

# q15: manual ROLLUP with UNION ALL (region x segment, region total, grand total)
rs = {}
for k in ALL:
    for key in ((region_name[store_region[S_STORE[k]]], cust_seg[S_CUST[k]]),
                (region_name[store_region[S_STORE[k]]], "ALL"), ("ALL", "ALL")):
        a = rs.setdefault(key, [0, 0])
        a[0] += 1; a[1] += S_AMT[k]
expect("q15_union_rollup", ["region", "segment", "sales", "revenue_cents"], [list(k) + v for k, v in sorted(rs.items())])

# q16: parameterized drill-down (store 17), checked once; the load test uses random stores
def add16(a, k):
    a[0] += 1; a[1] += S_AMT[k]
g = group(lambda k: cat_name[prod_cat[S_PROD[k]]] if S_STORE[k] == 17 else None, lambda: [0, 0], add16)
g.pop(None, None)
expect("q16_store_drilldown", ["category", "sales", "revenue_cents"], [[c] + v for c, v in sorted(g.items())])

# ---- parameterized variants: the answer changes with the parameter, and each execution is checked against the
# expected result for its own value. A cache that ignored parameters, or served stale results, would be caught.
PARAM = os.path.join(EXPECTED, "param")
months = sorted({(day_yr[d], day_mon[d]) for d in day_keys})
mwin = [(y * 10000 + m * 100 + 1, max(d for d in day_keys if day_yr[d] == y and day_mon[d] == m)) for y, m in months]
mon_of = lambda dk: dk // 100


def rank_desc(pairs):  # SQL RANK() over value DESC: 1 + number of strictly greater values
    vals = sorted((v for v, _ in pairs), reverse=True)
    first = {}
    for i, v in enumerate(vals):
        first.setdefault(v, i + 1)
    return [(first[v], v, p) for v, p in pairs]


p01, p11, p12m, p16 = {}, {}, {}, {}
for k in ALL:
    m, amt = mon_of(S_DATE[k]), S_AMT[k]
    a = p01.setdefault((m, region_name[store_region[S_STORE[k]]], day_yr[S_DATE[k]], day_qtr[S_DATE[k]]),
                       [0, 0, 0, 0, None, 0])
    a[0] += 1; a[1] += S_QTY[k]; a[2] += amt; a[3] += amt - S_COST[k]
    a[4] = amt if a[4] is None else min(a[4], amt); a[5] = max(a[5], amt)
    key = (m, S_PROD[k]); p11[key] = p11.get(key, 0) + amt
    key = (m, prod_cat[S_PROD[k]]); p12m[key] = p12m.get(key, 0) + amt
    a = p16.setdefault((S_STORE[k], cat_name[prod_cat[S_PROD[k]]]), [0, 0]); a[0] += 1; a[1] += amt
p01_params, p11_params, p12_params, p16_params = [], [], [], []
for d0, d1 in mwin:
    m = d0 // 100
    rows = [[r, y, q] + v for (mm, r, y, q), v in sorted(p01.items()) if mm == m]
    write(os.path.join(PARAM, "p01_%d.csv" % m), ["region", "yr", "qtr", "sales", "units", "revenue_cents", "margin_cents",
                                                 "min_sale", "max_sale"], rows)
    p01_params.append((d0, d1, "../expected/param/p01_%d.csv" % m))
    rows = []
    for c, name, _ in categories:
        ranked = rank_desc([(v, p) for (mm, p), v in p11.items() if mm == m and prod_cat[p] == c])
        rows += [[name, p, v, r] for r, v, p in sorted(ranked, key=lambda e: (e[0], e[2])) if r <= 3]
    rows.sort(key=lambda r: (r[0], r[3], r[1]))
    write(os.path.join(PARAM, "p11_%d.csv" % m), ["category", "product_id", "revenue_cents", "rnk"], rows)
    p11_params.append((d0, d1, "../expected/param/p11_%d.csv" % m))
for d0, _ in mwin[1:]:
    cut = d0 // 100
    rows = []
    for c, name, _ in categories:
        before = sum(v for (mm, cc), v in p12m.items() if cc == c and mm < cut)
        after = sum(v for (mm, cc), v in p12m.items() if cc == c and mm >= cut)
        rows.append([name, before, after, after - before])
    write(os.path.join(PARAM, "p12_%d.csv" % cut), ["category", "rev_before", "rev_after", "change_cents"], sorted(rows))
    p12_params.append((d0, "../expected/param/p12_%d.csv" % cut))
for st in range(1, N_STORES + 1):
    write(os.path.join(PARAM, "q16_%d.csv" % st), ["category", "sales", "revenue_cents"],
          [[c] + v for (s2, c), v in sorted(p16.items()) if s2 == st])
    p16_params.append((st, "../expected/param/q16_%d.csv" % st))
write(os.path.join(DATA, "p01_months.csv"), ["d0", "d1", "expect"], p01_params)
write(os.path.join(DATA, "p11_months.csv"), ["d0", "d1", "expect"], p11_params)
write(os.path.join(DATA, "p12_cuts.csv"), ["cut", "expect"], p12_params)
print("  param variants: %d p01, %d p11, %d p12, %d q16 expected files" % (len(p01_params), len(p11_params), len(p12_params), len(p16_params)))

# ---- read/write invariant test: transfers between accounts (lower id updated first, so no deadlocks) --------
rnd = random.Random(42)
pairs = []
for _ in range(5000):
    a, b = sorted(rnd.sample(range(1, N_ACCOUNTS + 1), 2))
    pairs.append((a, b, rnd.randint(-500, 500)))
write(os.path.join(DATA, "transfers.csv"), ["a", "b", "amt"], pairs)
write(os.path.join(DATA, "stores.csv"), ["store_id", "expect"], p16_params)
print("done: %d sales rows" % N)
