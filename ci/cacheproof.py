"""Cache-proof workload: diverse BI query templates whose answer changes with every execution.

Every timed execution binds a parameter row that no earlier execution in the same server lifetime used, so a
result cache, a subresult cache keyed on predicates, or a summary precomputed for one fixed query never answers
it. The parameters change the answer itself; they are not an always-true nonce an engine could prove away.

Each execution is verified. The statement wraps the template in a fingerprint:

    SELECT COUNT(*) AS ok
    FROM (SELECT COUNT(*) n, SUM(a) sa, SUM(a * k + b) sw FROM (<template>) q) f
    WHERE n = :e_n AND sa = :e_sa AND sw = :e_sw

and the expected fingerprint travels in the same parameter row. It is computed here with numpy from the
generator's formulas (examples/bi/gen.py), independently of every database. A wrong answer returns ok=0 and
dbMeter counts it as wrong. The checks also compare complete template results for a few rows per template.

The data is the BI retail star schema (examples/bi): 6 regions, 300 stores, 24 categories, 2,000 products,
100,000 customers, 730 days and N sales rows.

With skew, the same rows are reassigned: 80% of sales go to 1,000 customers (1%) and half of them to 3 of the 300
stores. Amounts do not change. The skewed sales files and their fingerprints are written here (write_sales), and
every expected answer is computed from the skewed data.
"""
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
import csv
from datetime import date, timedelta
import os
from pathlib import Path
import random

import numpy as np

P = 2147483647
HOT_CUSTOMERS, HOT_STORES = 1000, 3
N_STORES, N_CATS, N_PRODUCTS, N_CUSTOMERS, N_DAYS = 300, 24, 2000, 100_000, 730
SIZES = ['S', 'M', 'L']
DEPTS = ['Grocery', 'Electronics', 'Apparel', 'Home']
SEGMENTS = ['Consumer', 'Corporate', 'Home Office', 'Small Business']
COUNTRIES = ['Brazil', 'Canada', 'China', 'France', 'Germany', 'India', 'Israel', 'Italy', 'Japan', 'Mexico',
             'Spain', 'UK']
DATE_KEYS = np.array([(lambda d: d.year * 10000 + d.month * 100 + d.day)(date(2025, 1, 1) + timedelta(days=i))
                      for i in range(N_DAYS)], dtype=np.int64)


CHUNK = 1 << 20   # rows per streamed chunk: the oracle's memory does not grow with the data
# The day-ordered copy on disk, in the smallest exact types (amounts stay below 7 x 20,099 cents).
STORED = dict(day=np.int16, store=np.int16, product=np.int16, customer=np.int32, qty=np.int8, disc=np.int8,
              amount=np.int32, cost=np.int32, region=np.int8, cat=np.int8)


class Data:
    """The BI data, regenerated with numpy from the formulas of examples/bi/gen.py.

    Every sales column is a function of the row id, so rows are computed in chunks (columns) and never held whole.
    Answers read a day-ordered copy written once to disk (`directory`, ~22 bytes a row), a contiguous slice per date
    window, in chunks of CHUNK rows; the per-customer monthly totals of c14 are a small cube. Memory stays at a few
    hundred MB at any row count; the copy on disk sits in the page cache, which the OS can reclaim."""

    def __init__(self, n, skew=False, directory=None):
        self.n, self.skew = n, skew
        prod = np.arange(N_PRODUCTS + 1, dtype=np.int64)
        price = 100 + (prod * 7919) % 20000
        self.p_cat = (prod * 13) % N_CATS + 1
        self.p_brand = prod % 40 + 1
        self.p_price = price
        self.p_cost = price * (40 + prod % 30) // 100
        self.p_launch = 2018 + prod % 9
        store = np.arange(N_STORES + 1, dtype=np.int64)
        self.st_region = (store * 7) % 6 + 1
        self.st_size = store % 3
        cust = np.arange(N_CUSTOMERS + 1, dtype=np.int64)
        self.cu_segment = cust % 4
        self.cu_country = (cust // 4 * 5) % 12
        self.cu_signup = 2015 + (cust * 17) % 12
        self.c_dept = np.arange(N_CATS + 1) % 4
        days = [date(2025, 1, 1) + timedelta(days=d) for d in range(N_DAYS)]
        self.d_yr = np.array([d.year for d in days])
        self.d_mon = np.array([d.month for d in days])
        self.d_weekend = np.array([1 if d.isoweekday() >= 6 else 0 for d in days])
        self.directory, self.by_day, self._fingerprint = directory, None, None

    def columns(self, lo, hi):
        """Sales rows with lo < id <= hi, computed from the id."""
        i = np.arange(lo + 1, hi + 1, dtype=np.int64)
        product = (i * 1103515245) % P % N_PRODUCTS + 1
        qty = (i * 1226874159) % P % 7 + 1
        disc = (i * 630360016) % P % 6 * 5
        cols = dict(id=i, day=(i * 1583458089) % P % N_DAYS, store=(i * 950706376) % P % N_STORES + 1,
                    product=product, customer=(i * 742938285) % P % N_CUSTOMERS + 1, qty=qty, disc=disc,
                    amount=qty * self.p_price[product] * (100 - disc) // 100, cost=qty * self.p_cost[product])
        if self.skew:
            hot = (i * 1043618065) % P % 100
            cols['customer'] = np.where(hot < 80, cols['customer'] % HOT_CUSTOMERS + 1, cols['customer'])
            hot = (i * 1356472631) % P % 100
            cols['store'] = np.where(hot < 50, cols['store'] % HOT_STORES + 1, cols['store'])
        cols['region'] = self.st_region[cols['store']]
        cols['cat'] = self.p_cat[product]
        return cols

    def chunks(self, n=None):
        n = self.n if n is None else n
        for lo in range(0, n, CHUNK):
            yield self.columns(lo, min(lo + CHUNK, n))

    def fingerprint(self, n=None):
        """Matches expected/f_sales.csv and f_sales2.csv of examples/bi/gen.py for the same row count; n: the first n
        rows only (gen.py's own data when it was run for fewer rows)."""
        if n is not None and n != self.n:
            return fingerprint_of(self.chunks(n), n)
        if self._fingerprint is None:
            self._fingerprint = fingerprint_of(self.chunks(), self.n)
        return list(self._fingerprint)

    def prepare(self):
        """Builds what the answers read, once: before worker processes fork, so they share it."""
        if self.by_day is None:
            self._build(self.directory)
        return self

    def _build(self, store):
        import tempfile
        import shutil
        import weakref
        if store is None:
            store = tempfile.mkdtemp(prefix='cacheproof-oracle-')
            weakref.finalize(self, shutil.rmtree, store, True)
        store = Path(store)
        store.mkdir(parents=True, exist_ok=True)
        # Pass 1: rows per day (where each day's slice starts) and the c14 cube.
        per_day = np.zeros(N_DAYS, dtype=np.int64)
        months = (N_CUSTOMERS + 1) * 24
        self.cust_n = np.zeros(months, dtype=np.int64)
        self.cust_amount = np.zeros(months, dtype=np.int64)
        for c in self.chunks():
            per_day += np.bincount(c['day'], minlength=N_DAYS)
            key = c['customer'] * 24 + (self.d_yr[c['day']] - 2025) * 12 + self.d_mon[c['day']] - 1
            n, s = group_sums(key, months, c['amount'])
            self.cust_n += n
            self.cust_amount += s
        self.day_start = np.concatenate([[0], np.cumsum(per_day)])
        # Pass 2: every chunk's rows into their days' slices, in id order within a day.
        self.by_day = {k: np.lib.format.open_memmap(store / f'{k}.npy', mode='w+', dtype=t, shape=(self.n,))
                       for k, t in STORED.items()}
        cursor = self.day_start[:-1].copy()
        for c in self.chunks():
            order = np.argsort(c['day'], kind='stable')
            day = c['day'][order]
            count = np.bincount(day, minlength=N_DAYS)
            first = np.concatenate([[0], np.cumsum(count)])[:-1]
            dest = cursor[day] + np.arange(len(day)) - first[day]
            for k, column in self.by_day.items():
                column[dest] = c[k][order]
            cursor += count
        for column in self.by_day.values():
            column.flush()

    def window_chunks(self, d0, d1):
        """Sales rows with d0 <= day index <= d1, as int64 columns in chunks of at most CHUNK rows (at least one,
        possibly empty)."""
        self.prepare()
        lo, hi = int(self.day_start[d0]), int(self.day_start[d1 + 1])
        for start in range(lo, max(hi, lo + 1), CHUNK):
            yield _Chunk(self.by_day, start, min(start + CHUNK, hi))

    def group(self, d0, d1, select, size):
        """Over the window: [COUNT(*), SUM(v) for each v] per integer key in [0, size), exact int64 arrays.
        select(w) returns (mask, keys, [values]) for one chunk w."""
        total = None
        for w in self.window_chunks(d0, d1):
            mask, keys, values = select(w)
            part = group_sums(keys[mask], size, *(v[mask] for v in values))
            total = part if total is None else [a + b for a, b in zip(total, part)]
        return total


def fingerprint_of(chunks, n):
    sums = [0] * 9
    for c in chunks:
        for k, v in enumerate((c['id'], DATE_KEYS[c['day']], c['store'], c['product'], c['customer'], c['qty'],
                               c['disc'], c['amount'], c['cost'])):
            sums[k] += int(v.sum())
    return [n] + sums


class _Chunk(dict):
    """One chunk of the day-ordered copy: a column is read and widened to int64 only when a template uses it."""

    def __init__(self, columns, start, end):
        super().__init__()
        self.columns, self.start, self.end = columns, start, end

    def __missing__(self, name):
        value = self[name] = np.asarray(self.columns[name][self.start:self.end], dtype=np.int64)
        return value


def group_sums(keys, size, *values):
    """[COUNT(*), SUM(v)...] per key in [0, size). float64 bincounts are exact while a chunk's partial sums stay below
    2**53: a chunk of 2**20 rows sums to under 2**38."""
    out = [np.bincount(keys, minlength=size).astype(np.int64)]
    for v in values:
        out.append(np.rint(np.bincount(keys, weights=v.astype(np.float64), minlength=size)).astype(np.int64))
    return out


def present(count, *sums, offset=0):
    """(key, sum...) rows for the keys that have rows, in key order."""
    return [(int(k) + offset, *(int(s[k]) for s in sums)) for k in np.nonzero(count)[0]]


def write_sales(db, build, expected, chunk=1_000_000):
    """The sales files of examples/bi/gen.py, regenerated from db (skewed), and their two fingerprint results."""
    with open(Path(build) / 'sales.csv', 'w') as whole:
        for k, lo in enumerate(range(0, db.n, chunk)):
            c = db.columns(lo, min(lo + chunk, db.n))
            table = np.stack([c['id'], DATE_KEYS[c['day']], c['store'], c['product'], c['customer'], c['qty'],
                              c['disc'], c['amount'], c['cost']], axis=1)
            np.savetxt(whole, table, fmt='%d', delimiter=',')
            np.savetxt(Path(build) / f'sales_{k}.csv', table, fmt='%d', delimiter=',')
    f = db.fingerprint()
    write_csv(Path(expected) / 'f_sales.csv', ['row_count', 'sum_id', 'sum_date_key', 'sum_store', 'sum_product'],
              [f[:5]])
    write_csv(Path(expected) / 'f_sales2.csv', ['sum_customer', 'sum_qty', 'sum_disc', 'sum_amount', 'sum_cost'],
              [f[5:]])


def window_params(rng, shortest=7, longest=120):
    length = rng.randint(shortest, longest)
    d0 = rng.randint(0, N_DAYS - length)
    return d0, d0 + length - 1


def exact_groups(keys, a, b):
    """(k, SUM(a), SUM(b)) per distinct key, sorted by key; a or b None means COUNT(*).

    Sums use float64 bincounts, which are exact while every partial sum stays below 2**53 (checked)."""
    keys = np.asarray(keys, dtype=np.int64)
    if not len(keys):
        return []
    lo = int(keys.min())
    idx = keys - lo
    count = np.bincount(idx)
    present = np.nonzero(count)[0]
    out = []
    for values in (a, b):
        if values is None:
            out.append(count[present])
            continue
        values = np.asarray(values, dtype=np.int64)
        if int(np.abs(values).sum()) >= 2**53:
            raise OverflowError('sum exceeds the exact float64 range')
        out.append(np.rint(np.bincount(idx, weights=values.astype(np.float64))[present]).astype(np.int64))
    return [(int(k) + lo, int(x), int(y)) for k, x, y in zip(present, *out)]


# ------------------------------------------------------------------------------------------------- templates
# Each template: SQL with :{name:type} parameters producing integer columns k, a, b; a parameter generator; an
# oracle returning the complete result as sorted (k, a, b) rows. Date windows are day indexes in the oracle and
# date keys in SQL.

class Template:
    def __init__(self, name, sql, params, oracle):
        self.name, self.sql, self.params, self.oracle = name, sql.strip(), params, oracle


def dk(day):
    return int(DATE_KEYS[day])


def t_grid(rng):
    d0, d1 = window_params(rng)
    return dict(d0=d0, d1=d1, qmin=rng.randint(1, 7), dmax=rng.choice([0, 5, 10, 15, 20, 25]))


def o_grid(db, p):
    n, rev = db.group(p['d0'], p['d1'], lambda w: ((w['qty'] >= p['qmin']) & (w['disc'] <= p['dmax']),
                                                   w['region'] * 100 + w['cat'], [w['amount']]), 700)
    return [(k, int(n[k]), int(rev[k])) for k in sorted(r * 100 + c for r in range(1, 7) for c in range(1, N_CATS + 1))]


def t_store_pivot(rng):
    d0, d1 = window_params(rng, 14, 200)
    r1, r2 = rng.sample(range(1, 7), 2)
    s0 = rng.randint(1, 250)
    return dict(d0=d0, d1=d1, r1=r1, r2=r2, s0=s0, s1=s0 + rng.randint(10, 120),
                dmax=rng.choice([10, 15, 20, 25]), qmin=rng.randint(1, 5))


def o_store_pivot(db, p):
    def select(w):
        m = (np.isin(w['region'], [p['r1'], p['r2']]) & (w['store'] >= p['s0']) & (w['store'] <= p['s1'])
             & (w['disc'] <= p['dmax']) & (w['qty'] >= p['qmin']))
        return m, w['store'], [np.where(w['disc'] >= 10, w['amount'], 0), np.where(w['qty'] > 4, w['cost'], 0)]
    return present(*db.group(p['d0'], p['d1'], select, N_STORES + 1))


def t_margin_top(rng):
    d0, d1 = window_params(rng, 20, 240)
    return dict(d0=d0, d1=d1, seg=rng.choice(SEGMENTS), ly=rng.randint(2018, 2025))


def o_margin_top(db, p):
    rows = present(*db.group(p['d0'], p['d1'], lambda w: (
        (db.cu_segment[w['customer']] == SEGMENTS.index(p['seg'])) & (db.p_launch[w['product']] >= p['ly']),
        w['product'], [w['amount'] - w['cost'], w['qty']]), N_PRODUCTS + 1))
    rows.sort(key=lambda r: (-r[1], r[0]))
    return sorted(rows[:25])


def t_having(rng):
    d0, d1 = window_params(rng, 30, 365)
    c0 = rng.randint(1, N_CUSTOMERS - 20000)
    return dict(d0=d0, d1=d1, c0=c0, c1=c0 + rng.randint(2000, 20000), thr=rng.randint(20_000, 400_000))


def o_having(db, p):
    n, total = db.group(p['d0'], p['d1'], lambda w: ((w['customer'] >= p['c0']) & (w['customer'] <= p['c1']),
                                                     w['customer'] - p['c0'], [w['amount']]), p['c1'] - p['c0'] + 1)
    return [(k, a, b) for k, a, b in present(n, total, n, offset=p['c0']) if a > p['thr']]


def t_nested_in(rng):
    d0, d1 = window_params(rng, 30, 400)
    p0 = rng.randint(100, 15000)
    return dict(d0=d0, d1=d1, p0=p0, p1=p0 + rng.randint(1000, 8000), dept=rng.choice(DEPTS),
                y0=rng.randint(2015, 2025), country=rng.choice(COUNTRIES))


def o_nested_in(db, p):
    # The IN lists are dimension attributes: decide them once per product and customer, then look rows up.
    price = db.p_price
    products = (price >= p['p0']) & (price <= p['p1']) & (db.c_dept[db.p_cat] == DEPTS.index(p['dept']))
    customers = (db.cu_signup >= p['y0']) & (db.cu_country == COUNTRIES.index(p['country']))
    n, rev = db.group(p['d0'], p['d1'], lambda w: (products[w['product']] & customers[w['customer']],
                                                   w['region'], [w['amount']]), 7)
    return present(n, n, rev)


def t_churn(rng):
    a0, a1 = window_params(rng, 30, 300)
    b0, b1 = window_params(rng, 3, 30)
    c0 = rng.randint(1, N_CUSTOMERS - 30000)
    return dict(c0=c0, c1=c0 + rng.randint(5000, 30000), a0=a0, a1=a1, b0=b0, b1=b1)


def o_churn(db, p):
    bought = np.zeros(N_CUSTOMERS + 1, dtype=bool)
    for w in db.window_chunks(p['a0'], p['a1']):
        bought[w['customer']] = True
    for w in db.window_chunks(p['b0'], p['b1']):
        bought[w['customer']] = False
    ids = np.nonzero(bought[p['c0']:p['c1'] + 1])[0].astype(np.int64) + p['c0']
    return exact_groups(db.cu_signup[ids], None, ids)


def t_before_after(rng):
    d0, d1 = window_params(rng, 20, 365)
    return dict(d0=d0, d1=d1, cut=rng.randint(d0 + 1, d1), smax=rng.randint(20, 300))


def o_before_after(db, p):
    out = []
    for lo, hi in ((p['d0'], p['cut'] - 1), (p['cut'], p['d1'])):
        n, rev = db.group(lo, hi, lambda w: (w['store'] <= p['smax'], w['cat'], [w['amount']]), N_CATS + 1)
        out.append({k: a for k, a in present(n, rev)})
    before, after = out
    return [(k, before[k], after[k]) for k in sorted(set(before) & set(after))]


def t_share(rng):
    d0, d1 = window_params(rng, 10, 200)
    return dict(d0=d0, d1=d1, brand='Brand %02d' % rng.randint(1, 40))


def o_share(db, p):
    brand = int(p['brand'][6:])
    total = 0

    def select(w):
        nonlocal total
        total += int(w['amount'].sum())
        return db.p_brand[w['product']] == brand, w['product'], [w['amount']]
    n, rev = db.group(p['d0'], p['d1'], select, N_PRODUCTS + 1)
    return [r for r in present(n, rev, n) if r[1] * SHARE_DEN > total]


def t_union(rng):
    d0, d1 = window_params(rng, 7, 90)
    return dict(mon=rng.randint(1, 12), qmin=rng.randint(1, 7), disc=rng.choice([0, 5, 10, 15, 20, 25]), d0=d0, d1=d1)


def o_union(db, p):
    n, rev = np.zeros(N_CATS + 1, dtype=np.int64), np.zeros(N_CATS + 1, dtype=np.int64)
    for day in np.nonzero((db.d_weekend == 1) & (db.d_mon == p['mon']))[0]:   # each such day is its own slice
        dn, drev = db.group(day, day, lambda w: (w['qty'] >= p['qmin'], w['cat'], [w['amount']]), N_CATS + 1)
        n, rev = n + dn, rev + drev
    first = present(n, n, rev)
    n, cost = db.group(p['d0'], p['d1'], lambda w: (w['disc'] == p['disc'], w['region'], [w['cost']]), 7)
    second = present(n, n, cost, offset=100)
    return sorted(first + second)


def t_day_grid(rng):
    d0, d1 = window_params(rng, 3, 45)
    return dict(d0=d0, d1=d1, sz=rng.choice(SIZES), cmax=rng.randint(10_000, N_CUSTOMERS))


def o_day_grid(db, p):
    d0, d1 = p['d0'], p['d1']
    n, rev = db.group(d0, d1, lambda w: ((db.st_size[w['store']] == SIZES.index(p['sz'])) & (w['customer'] <= p['cmax']),
                                         (w['day'] - d0) * 7 + w['region'], [w['amount']]), (d1 - d0 + 1) * 7)
    # Date keys grow with the day and regions are below 10, so (day, region) order is key order.
    return [(int((DATE_KEYS[d] - 20250000) * 10 + r), int(n[(d - d0) * 7 + r]), int(rev[(d - d0) * 7 + r]))
            for d in range(d0, d1 + 1) for r in range(1, 7)]


def t_star(rng):
    c0 = rng.randint(1, N_CUSTOMERS - 40000)
    return dict(dept=rng.choice(DEPTS), sz=rng.choice(SIZES), country=rng.choice(COUNTRIES), yr=rng.choice([2025, 2026]),
                c0=c0, c1=c0 + rng.randint(5000, 40000))


def o_star(db, p):
    d0, d1 = (0, 364) if p['yr'] == 2025 else (365, N_DAYS - 1)
    # Each dimension's filter decided once per member, then one lookup per row and dimension.
    cats = db.c_dept == DEPTS.index(p['dept'])
    stores = db.st_size == SIZES.index(p['sz'])
    customers = db.cu_country == COUNTRIES.index(p['country'])
    customers[:p['c0']] = False
    customers[p['c1'] + 1:] = False
    n, rev = db.group(d0, d1, lambda c: (customers[c['customer']] & stores[c['store']] & cats[c['cat']],
                                         db.d_mon[c['day']], [c['amount']]), 13)
    return present(n, n, rev)


def t_distinct(rng):
    d0, d1 = window_params(rng, 7, 180)
    return dict(d0=d0, d1=d1, cat=rng.randint(1, N_CATS), qmax=rng.randint(1, 7))


def o_distinct(db, p):
    seen = np.zeros((7, N_CUSTOMERS + 1), dtype=bool)   # which customers bought, per region
    n = np.zeros(7, dtype=np.int64)
    for w in db.window_chunks(p['d0'], p['d1']):
        m = (w['cat'] == p['cat']) & (w['qty'] <= p['qmax'])
        seen[w['region'][m], w['customer'][m]] = True
        n += np.bincount(w['region'][m], minlength=7)
    return [(int(r), int(seen[r].sum()), int(n[r])) for r in np.nonzero(n)[0]]


def t_id_range(rng, n):
    i0 = rng.randint(1, n - 5000)
    return dict(i0=i0, i1=i0 + rng.randint(100, 5000), qmin=rng.randint(1, 7))


def o_id_range(db, p):
    c = db.columns(p['i0'] - 1, min(p['i1'], db.n))   # computed from the ids: nothing stored
    m = c['qty'] >= p['qmin']
    return exact_groups(c['disc'][m], None, c['amount'][m])


def t_customer(rng):
    # With skewed data, half of the lookups hit the hot customers, whose histories are 80 times longer.
    hot = _DB is not None and _DB.skew and rng.random() < 0.5
    return dict(cust=rng.randint(1, HOT_CUSTOMERS if hot else N_CUSTOMERS), yr=rng.choice([2025, 2026]))


def o_customer(db, p):
    lo = p['cust'] * 24 + (p['yr'] - 2025) * 12   # the customer's 12 months of that year in the cube
    db.prepare()
    return present(db.cust_n[lo:lo + 12], db.cust_n[lo:lo + 12], db.cust_amount[lo:lo + 12], offset=1)


SHARE_DEN = 2000   # products with more than 1/2000 of the window's revenue
DATE_WINDOW = 's.date_key >= :{d0:int} AND s.date_key <= :{d1:int}'

TEMPLATES = [
    Template('c01_cross_grid', f'''
SELECT g.rid * 100 + g.cid AS k, COALESCE(x.n, 0) AS a, COALESCE(x.rev, 0) AS b
FROM (SELECT r.id AS rid, c.id AS cid FROM regions r CROSS JOIN categories c) g
LEFT JOIN (SELECT st.region_id AS rid, p.category_id AS cid, COUNT(*) AS n, SUM(s.amount_cents) AS rev
           FROM sales s
           JOIN stores st ON st.id = s.store_id
           JOIN products p ON p.id = s.product_id
           WHERE {DATE_WINDOW} AND s.quantity >= :{{qmin:int}} AND s.discount_pct <= :{{dmax:int}}
           GROUP BY st.region_id, p.category_id) x ON x.rid = g.rid AND x.cid = g.cid
''', t_grid, o_grid),
    Template('c02_store_pivot', f'''
SELECT st.id AS k,
       SUM(CASE WHEN s.discount_pct >= 10 THEN s.amount_cents ELSE 0 END) AS a,
       SUM(CASE WHEN s.quantity > 4 THEN s.cost_cents ELSE 0 END) AS b
FROM sales s
JOIN stores st ON st.id = s.store_id
WHERE st.region_id IN (:{{r1:int}}, :{{r2:int}}) AND st.id >= :{{s0:int}} AND st.id <= :{{s1:int}}
  AND s.discount_pct <= :{{dmax:int}} AND s.quantity >= :{{qmin:int}} AND {DATE_WINDOW}
GROUP BY st.id
''', t_store_pivot, o_store_pivot),
    Template('c03_margin_top', f'''
SELECT p.id AS k, SUM(s.amount_cents - s.cost_cents) AS a, SUM(s.quantity) AS b
FROM sales s
JOIN products p ON p.id = s.product_id
JOIN customers cu ON cu.id = s.customer_id
WHERE cu.segment = :{{seg}} AND p.launch_year >= :{{ly:int}} AND {DATE_WINDOW}
GROUP BY p.id
ORDER BY SUM(s.amount_cents - s.cost_cents) DESC, p.id
LIMIT 25
''', t_margin_top, o_margin_top),
    Template('c04_having_band', f'''
SELECT s.customer_id AS k, SUM(s.amount_cents) AS a, COUNT(*) AS b
FROM sales s
WHERE s.customer_id >= :{{c0:int}} AND s.customer_id <= :{{c1:int}} AND {DATE_WINDOW}
GROUP BY s.customer_id
HAVING SUM(s.amount_cents) > :{{thr:long}}
''', t_having, o_having),
    Template('c05_nested_in', f'''
SELECT st.region_id AS k, COUNT(*) AS a, SUM(s.amount_cents) AS b
FROM sales s
JOIN stores st ON st.id = s.store_id
WHERE s.product_id IN (SELECT p.id FROM products p
                       WHERE p.unit_price_cents >= :{{p0:int}} AND p.unit_price_cents <= :{{p1:int}}
                         AND p.category_id IN (SELECT c.id FROM categories c WHERE c.dept = :{{dept}}))
  AND s.customer_id IN (SELECT cu.id FROM customers cu WHERE cu.signup_year >= :{{y0:int}} AND cu.country = :{{country}})
  AND {DATE_WINDOW}
GROUP BY st.region_id
''', t_nested_in, o_nested_in),
    Template('c06_churn_not_in', '''
SELECT cu.signup_year AS k, COUNT(*) AS a, SUM(cu.id) AS b
FROM customers cu
WHERE cu.id >= :{c0:int} AND cu.id <= :{c1:int}
  AND cu.id IN (SELECT s.customer_id FROM sales s WHERE s.date_key >= :{a0:int} AND s.date_key <= :{a1:int})
  AND cu.id NOT IN (SELECT s.customer_id FROM sales s WHERE s.date_key >= :{b0:int} AND s.date_key <= :{b1:int})
GROUP BY cu.signup_year
''', t_churn, o_churn),
    Template('c07_before_after', '''
SELECT c.id AS k, x.rev AS a, y.rev AS b
FROM categories c
JOIN (SELECT p.category_id AS cid, SUM(s.amount_cents) AS rev
      FROM sales s JOIN products p ON p.id = s.product_id
      WHERE s.date_key >= :{d0:int} AND s.date_key < :{cut:int} AND s.store_id <= :{smax:int}
      GROUP BY p.category_id) x ON x.cid = c.id
JOIN (SELECT p.category_id AS cid, SUM(s.amount_cents) AS rev
      FROM sales s JOIN products p ON p.id = s.product_id
      WHERE s.date_key >= :{cut:int} AND s.date_key <= :{d1:int} AND s.store_id <= :{smax:int}
      GROUP BY p.category_id) y ON y.cid = c.id
''', t_before_after, o_before_after),
    Template('c08_scalar_share', f'''
SELECT t.k, t.a, t.b
FROM (SELECT p.id AS k, SUM(s.amount_cents) AS a, COUNT(*) AS b
      FROM sales s JOIN products p ON p.id = s.product_id
      WHERE p.brand = :{{brand}} AND {DATE_WINDOW}
      GROUP BY p.id) t
CROSS JOIN (SELECT SUM(s2.amount_cents) AS total FROM sales s2
            WHERE s2.date_key >= :{{d0:int}} AND s2.date_key <= :{{d1:int}}) g
WHERE t.a * {SHARE_DEN} > g.total
''', t_share, o_share),
    Template('c09_union_all', f'''
SELECT p.category_id AS k, COUNT(*) AS a, SUM(s.amount_cents) AS b
FROM sales s
JOIN products p ON p.id = s.product_id
JOIN days d ON d.date_key = s.date_key
WHERE d.is_weekend = 1 AND d.mon = :{{mon:int}} AND s.quantity >= :{{qmin:int}}
GROUP BY p.category_id
UNION ALL
SELECT 100 + st.region_id AS k, COUNT(*) AS a, SUM(s.cost_cents) AS b
FROM sales s
JOIN stores st ON st.id = s.store_id
WHERE s.discount_pct = :{{disc:int}} AND {DATE_WINDOW}
GROUP BY st.region_id
''', t_union, o_union),
    Template('c10_day_region_grid', f'''
SELECT (g.dk - 20250000) * 10 + g.rid AS k, COALESCE(x.n, 0) AS a, COALESCE(x.rev, 0) AS b
FROM (SELECT d.date_key AS dk, r.id AS rid FROM days d CROSS JOIN regions r
      WHERE d.date_key >= :{{d0:int}} AND d.date_key <= :{{d1:int}}) g
LEFT JOIN (SELECT s.date_key AS dk, st.region_id AS rid, COUNT(*) AS n, SUM(s.amount_cents) AS rev
           FROM sales s JOIN stores st ON st.id = s.store_id
           WHERE st.size_class = :{{sz}} AND s.customer_id <= :{{cmax:int}} AND {DATE_WINDOW}
           GROUP BY s.date_key, st.region_id) x ON x.dk = g.dk AND x.rid = g.rid
''', t_day_grid, o_day_grid),
    Template('c11_star_month', '''
SELECT d.mon AS k, COUNT(*) AS a, SUM(s.amount_cents) AS b
FROM sales s
JOIN days d ON d.date_key = s.date_key
JOIN stores st ON st.id = s.store_id
JOIN products p ON p.id = s.product_id
JOIN categories c ON c.id = p.category_id
JOIN customers cu ON cu.id = s.customer_id
WHERE c.dept = :{dept} AND st.size_class = :{sz} AND cu.country = :{country} AND d.yr = :{yr:int}
  AND cu.id >= :{c0:int} AND cu.id <= :{c1:int}
GROUP BY d.mon
''', t_star, o_star),
    Template('c12_distinct', f'''
SELECT st.region_id AS k, COUNT(DISTINCT s.customer_id) AS a, COUNT(*) AS b
FROM sales s
JOIN stores st ON st.id = s.store_id
JOIN products p ON p.id = s.product_id
WHERE p.category_id = :{{cat:int}} AND s.quantity <= :{{qmax:int}} AND {DATE_WINDOW}
GROUP BY st.region_id
''', t_distinct, o_distinct),
    Template('c13_id_range', '''
SELECT s.discount_pct AS k, COUNT(*) AS a, SUM(s.amount_cents) AS b
FROM sales s
WHERE s.id >= :{i0:long} AND s.id <= :{i1:long} AND s.quantity >= :{qmin:int}
GROUP BY s.discount_pct
''', None, o_id_range),
    Template('c14_customer_history', '''
SELECT d.mon AS k, COUNT(*) AS a, SUM(s.amount_cents) AS b
FROM sales s
JOIN days d ON d.date_key = s.date_key
WHERE s.customer_id = :{cust:int} AND d.yr = :{yr:int}
GROUP BY d.mon
''', t_customer, o_customer),
]
DAY_PARAMS = ('d0', 'd1', 'a0', 'a1', 'b0', 'b1', 'cut')


def wrapped(template):
    # COUNT(*) over the fingerprint row that matches: 1 when the answer is right, 0 otherwise. The comparison sits in
    # WHERE, not in CASE: IRDB cannot bind parameters inside CASE.
    return ('SELECT COUNT(*) AS ok\n'
            'FROM (SELECT COUNT(*) AS n, COALESCE(SUM(q.a), 0) AS sa, COALESCE(SUM(q.a * q.k + q.b), 0) AS sw\n'
            '      FROM (\n' + template.sql + '\n) q) f\n'
            'WHERE f.n = :{e_n:long} AND f.sa = :{e_sa:long} AND f.sw = :{e_sw:long}\n')


def fingerprint(rows):
    return len(rows), sum(a for _, a, _ in rows), sum(a * k + b for k, a, b in rows)


def sql_params(params):
    """Day indexes become date keys for SQL."""
    return {k: (dk(v) if k in DAY_PARAMS else v) for k, v in params.items()}


_DB = None   # set before the worker processes fork, so they share it copy-on-write


def _evaluate(job):
    index, seed, count, sales_rows = job
    template = TEMPLATES[index]
    rng = random.Random(seed)
    seen, rows = set(), []
    while len(rows) < count:
        params = t_id_range(rng, sales_rows) if template.params is None else template.params(rng)
        key = tuple(sorted(params.items()))
        if key in seen:
            continue
        seen.add(key)
        n, sa, sw = fingerprint(template.oracle(_DB, params))
        rows.append(dict(sql_params(params), e_n=n, e_sa=sa, e_sw=sw))
    return index, seed, rows


def write_csv(path, header, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


def generate(out, sales_rows, slices, pool, seed=20261207, workers=None, skew=False):
    """Writes sql/, the parameter pools params/<template>-<slice>.csv (disjoint across slices) and checks.

    Every slice holds `pool` distinct parameter rows per template; the rows of all slices of one template are
    distinct too, so one server lifetime can run every slice without repeating a parameter row."""
    out = Path(out)
    for sub in ('sql', 'params', 'expected'):
        (out / sub).mkdir(parents=True, exist_ok=True)
    global _DB
    db = _DB = Data(sales_rows, skew).prepare()   # its day-ordered copy is in a temporary directory, removed with it
    (out / 'expected/ok.csv').write_text('ok\n1\n')
    checks = []
    for template in TEMPLATES:
        (out / 'sql' / (template.name + '.sql')).write_text(wrapped(template))
        (out / 'sql' / (template.name + '-rows.sql')).write_text(
            'SELECT q.k, q.a, q.b FROM (\n' + template.sql + '\n) q\nORDER BY q.k\n')
    # One job per template: all its slices come from one stream, so rows never repeat across slices.
    jobs = [(i, seed * 1000 + i, pool * slices + 3, sales_rows) for i in range(len(TEMPLATES))]
    # Fail now, not hours in: a template with fewer distinct parameter rows than needed (c14 has 100,000 customers
    # x 2 years) would otherwise draw forever. Drawing parameters is cheap; computing their answers is not.
    for index, job_seed, count, _ in jobs:
        rng, seen, template = random.Random(job_seed), set(), TEMPLATES[index]
        for _ in range(20 * count + 1000):
            seen.add(tuple(sorted((t_id_range(rng, sales_rows) if template.params is None else template.params(rng)).items())))
            if len(seen) >= count:
                break
        else:
            raise ValueError(f'{template.name} has only ~{len(seen):,} distinct parameter rows, {count:,} needed '
                             f'(pool x slices + 3); use a smaller --pool or fewer client counts')
    with ProcessPoolExecutor(max_workers=workers or os.cpu_count(), mp_context=multiprocessing.get_context('fork')) as ex:
        for index, _, rows in ex.map(_evaluate, jobs):
            template = TEMPLATES[index]
            header = list(rows[0])
            for s in range(slices):
                part = rows[3 + s * pool:3 + (s + 1) * pool]
                write_csv(out / 'params' / f'{template.name}-{s}.csv', header, [[r[h] for h in header] for r in part])
            for c, row in enumerate(rows[:3]):
                params = {k: v for k, v in row.items() if not k.startswith('e_')}
                day_params = {k: int(np.searchsorted(DATE_KEYS, v)) if k in DAY_PARAMS else v for k, v in params.items()}
                full = template.oracle(db, day_params)
                name = f'{template.name}_{c}'
                write_csv(out / 'expected' / (name + '.csv'), ['k', 'a', 'b'], full)
                checks.append((name, template.name, params, row))
    lines = ['# Generated by ci/cacheproof.py: complete results for three parameter rows per template, then the',
             '# fingerprinted statement for the same rows (ok = 1).']
    for name, tname, params, row in checks:
        for kind, sql, expected in (('rows', f'sql/{tname}-rows.sql', f'expected/{name}.csv'),
                                    ('fp', f'sql/{tname}.sql', 'expected/ok.csv')):
            key = f'check.{name}_{kind}'
            lines += [f'{key}.file={sql}', f'{key}.expect.csv={expected}', f'{key}.expect.ordered=true']
            values = dict(params, **({k: v for k, v in row.items() if k.startswith('e_')} if kind == 'fp' else {}))
            lines += [f'{key}.param.{k}={v}' for k, v in values.items()]
    (out / 'checks.properties').write_text('\n'.join(lines) + '\n')
    return db.fingerprint()


def main():
    import argparse
    import json
    ap = argparse.ArgumentParser(description='Write the cache-proof workload (SQL, parameter pools, checks).')
    ap.add_argument('out', type=Path)
    ap.add_argument('--sales-rows', type=int, required=True)
    ap.add_argument('--slices', type=int, required=True, help='disjoint parameter pools, one per timed run')
    ap.add_argument('--pool', type=int, required=True, help='parameter rows per template and slice')
    ap.add_argument('--skew', action='store_true', help='skewed customers and stores (see the module docstring)')
    ap.add_argument('--workers', type=int, help='oracle processes (default: one per CPU); each needs a few hundred MB '
                                                'of scratch memory, whatever the row count')
    a = ap.parse_args()
    data = generate(a.out, a.sales_rows, a.slices, a.pool, workers=a.workers, skew=a.skew)
    (a.out / 'data-fingerprint.json').write_text(json.dumps(data) + '\n')


if __name__ == '__main__':
    main()
