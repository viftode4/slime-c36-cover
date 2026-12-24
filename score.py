# Scores cover.txt in the current folder: prints the block count if the blocks cover
# all 630 pairs of {1..36}, else 1000 + uncovered pairs. Lower is better. Plain python.
import itertools, sys
try:
    rows = [list(map(int, ln.split())) for ln in open("cover.txt") if ln.strip()]
except OSError:
    print(1000 + 630); sys.exit()
cov = set()
ok = True
for r in rows:
    if len(r) != 6 or len(set(r)) != 6 or any(not (1 <= x <= 36) for x in r):
        ok = False; break
    for p in itertools.combinations(sorted(r), 2):
        cov.add(p)
if not ok:
    print(1000 + 630); sys.exit()
allp = set(itertools.combinations(range(1, 37), 2))
u = len(allp - cov)
print(len(rows) if u == 0 else 1000 + u)
