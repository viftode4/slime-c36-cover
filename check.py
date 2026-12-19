import sys, itertools
def load(path):
    blocks=[]
    for line in open(path):
        p=[int(x) for x in line.replace(',',' ').split()]
        if p: blocks.append(sorted(set(p)))
    return blocks
def uncovered(blocks, v=36):
    cov=set()
    for b in blocks:
        assert len(b)==6, b
        assert all(1<=x<=v for x in b), b
        for pr in itertools.combinations(b,2): cov.add(pr)
    return [pr for pr in itertools.combinations(range(1,v+1),2) if pr not in cov]
if __name__=='__main__':
    bl=load(sys.argv[1]); u=uncovered(bl)
    print('blocks',len(bl),'uncovered',len(u), u[:10])
