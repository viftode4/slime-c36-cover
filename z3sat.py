#!/usr/bin/env python3
"""Exact check of the Z3-semiregular route to a 45-block covering C(36,6,2) (pairs of 36 points).

Points 0..35 (score.py uses 1..36; output is shifted). Z3 acts freely: point p = 3j+t, generator
maps t -> t+1 (mod 3) inside each of the 12 orbits {3j,3j+1,3j+2}. A cover of 45 blocks with no
fixed blocks is 15 base blocks, each with its 3 translates. Coverage is checked per pair orbit
(210 orbits of 3 pairs): an orbit is covered when some base block contains a member of it.

Symmetry used (both WLOG, both valid):
  * the block containing point 0 is base block 0 (it is translated into the base orbit);
  * point-orbits 1..11 are permuted so that base block 0's occupancy profile is nonincreasing,
    which commutes with the Z3 action.
The 12 cases are (k = points of block 0 in orbit 0, partition of 6-k over orbits 1..11, parts <= 3).

Usage:
  python3 z3sat.py --dry-run                 # write the DIMACS files, print sizes
  python3 z3sat.py --cases 0,3,7 --timeout 3600
  python3 z3sat.py --slot 2 --of 5 --timeout 36000   # cases with index % 5 == 2
Solvers: ./kissat or kissat on PATH (preferred), else pysat (cadical), else exits with an error.
Writes out/results.tsv, out/cnf/case-N.cnf and, on SAT, out/cover45.txt after an inline check.
Made by SLIME.
"""
import argparse
import itertools
import os
import shutil
import subprocess
import sys
import time

NPTS = 36
NORB = 12
NBASE = 15  # 15 base blocks x 3 translates = 45 blocks
BLOCK = 6


def shift(p, g):
    j, t = divmod(p, 3)
    return 3 * j + (t + g) % 3


def partitions(n, maxp):
    if n == 0:
        yield []
        return
    for p in range(min(n, maxp), 0, -1):
        for rest in partitions(n - p, p):
            yield [p] + rest


def cases():
    out = []
    for k in (1, 2, 3):
        for part in partitions(BLOCK - k, 3):
            if len(part) <= NORB - 1:
                prof = [k] + part + [0] * (NORB - 1 - len(part))
                out.append(prof)
    return out


class CNF:
    def __init__(self):
        self.clauses = []
        self.nv = NBASE * NPTS  # base variables 1..540

    def new(self):
        self.nv += 1
        return self.nv

    def atmost(self, xs, k):
        n = len(xs)
        if k >= n:
            return
        if k == 0:
            for x in xs:
                self.clauses.append([-x])
            return
        s = [[self.new() for _ in range(k)] for _ in range(n)]
        self.clauses.append([-xs[0], s[0][0]])
        for j in range(1, k):
            self.clauses.append([-s[0][j]])
        for i in range(1, n):
            self.clauses.append([-xs[i], s[i][0]])
            self.clauses.append([-s[i - 1][0], s[i][0]])
            for j in range(1, k):
                self.clauses.append([-xs[i], -s[i - 1][j - 1], s[i][j]])
                self.clauses.append([-s[i - 1][j], s[i][j]])
            self.clauses.append([-xs[i], -s[i - 1][k - 1]])

    def exact(self, xs, k):
        self.atmost(xs, k)
        self.atmost([-x for x in xs], len(xs) - k)


def v(i, p):
    return 1 + i * NPTS + p


def build(prof):
    c = CNF()
    for i in range(NBASE):
        c.exact([v(i, p) for p in range(NPTS)], BLOCK)
    c.clauses.append([v(0, 0)])
    for j in range(NORB):
        c.exact([v(0, 3 * j + t) for t in range(3)], prof[j])
    pairs = list(itertools.combinations(range(NPTS), 2))
    E = [dict() for _ in range(NBASE)]
    for i in range(NBASE):
        for (a, b) in pairs:
            e = c.new()
            c.clauses.append([-e, v(i, a)])
            c.clauses.append([-e, v(i, b)])
            E[i][(a, b)] = e
    seen = set()
    norb = 0
    for (a, b) in pairs:
        if (a, b) in seen:
            continue
        orb = sorted({tuple(sorted((shift(a, g), shift(b, g)))) for g in range(3)})
        for m in orb:
            seen.add(m)
        norb += 1
        c.clauses.append([E[i][m] for i in range(NBASE) for m in orb])
    assert norb == 210, norb
    return c


def write_dimacs(c, path):
    with open(path, "w") as f:
        f.write("p cnf %d %d\n" % (c.nv, len(c.clauses)))
        for cl in c.clauses:
            f.write(" ".join(map(str, cl)) + " 0\n")


def solve(path, timeout):
    exe = shutil.which("kissat")
    if exe is None and os.path.exists("./kissat"):
        os.chmod("./kissat", 0o755)  # packed data may lose the execute bit
        exe = "./kissat"
    if exe:
        try:
            r = subprocess.run([exe, "-q", path], capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return "UNKNOWN", None
        if r.returncode == 10:
            lits = []
            for ln in r.stdout.splitlines():
                if ln.startswith("v "):
                    lits += [int(x) for x in ln[2:].split()]
            return "SAT", lits
        if r.returncode == 20:
            return "UNSAT", None
        return "UNKNOWN", None
    try:
        from pysat.solvers import Solver
    except ImportError:
        sys.exit("no solver: need kissat on PATH or ./kissat, or python-sat")
    cls = []
    nv = 0
    with open(path) as f:
        for ln in f:
            if ln.startswith("p"):
                nv = int(ln.split()[2])
                continue
            cls.append([int(x) for x in ln.split()[:-1]])
    with Solver(name="cadical153", bootstrap_with=cls) as s:
        if s.solve():
            return "SAT", [x if s.get_model()[abs(x) - 1] > 0 else -x for x in range(1, nv + 1)]
        return "UNSAT", None


def decode(lits):
    pos = {x for x in lits if x > 0}
    base = []
    for i in range(NBASE):
        base.append([p for p in range(NPTS) if v(i, p) in pos])
    blocks = []
    for bl in base:
        for g in range(3):
            blocks.append(sorted(shift(p, g) + 1 for p in bl))
    return blocks


def check(blocks):
    cov = set()
    for b in blocks:
        if len(b) != BLOCK or len(set(b)) != BLOCK:
            return False, 1000
        for p in itertools.combinations(sorted(b), 2):
            cov.add(p)
    allp = set(itertools.combinations(range(1, NPTS + 1), 2))
    u = len(allp - cov)
    return u == 0, u


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default="")
    ap.add_argument("--slot", type=int, default=None)
    ap.add_argument("--of", type=int, default=5)
    ap.add_argument("--timeout", type=float, default=3600)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--out", default="z3out")
    a = ap.parse_args()
    allc = cases()
    if a.cases:
        idx = [int(x) for x in a.cases.split(",")]
    elif a.slot is not None:
        idx = [i for i in range(len(allc)) if i % a.of == a.slot]
    else:
        idx = list(range(len(allc)))
    os.makedirs(os.path.join(a.out, "cnf"), exist_ok=True)
    res = os.path.join(a.out, "results.tsv")
    print("cases total %d, running %s" % (len(allc), idx))
    for n in idx:
        prof = allc[n]
        c = build(prof)
        path = os.path.join(a.out, "cnf", "case-%d.cnf" % n)
        write_dimacs(c, path)
        if a.dry_run:
            print("case %d profile %s vars %d clauses %d" % (n, prof, c.nv, len(c.clauses)))
            continue
        t0 = time.time()
        status, lits = solve(path, a.timeout)
        dt = time.time() - t0
        with open(res, "a") as f:
            f.write("%d\t%s\t%s\t%.1f\t%d\t%d\n" % (n, prof[:12], status, dt, c.nv, len(c.clauses)))
        print("case %d %s %.1fs" % (n, status, dt), flush=True)
        if status == "SAT":
            blocks = decode(lits)
            ok, u = check(blocks)
            print("SAT decoded: blocks %d, check ok=%s uncovered=%d" % (len(blocks), ok, u))
            if ok:
                with open(os.path.join(a.out, "cover45.txt"), "w") as f:
                    for b in sorted(blocks):
                        f.write(" ".join(map(str, b)) + "\n")
                print("FOUND 45: %s" % os.path.join(a.out, "cover45.txt"))
            return
    print("done: no SAT in this run")


if __name__ == "__main__":
    main()
