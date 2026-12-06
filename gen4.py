import sys,itertools,collections,random
rec,drop,nfix,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
B=[list(map(int,l.split())) for l in open(rec) if len(l.split())==6]
deg=collections.Counter(x for b in B for x in b)
S={p for p,d in deg.items() if d==7}
F=int(sys.argv[5]) if len(sys.argv)>5 else 0
random.seed(seed*7+1); S=set(sorted(S)); S-=set(random.sample(sorted(S),F)); O=[p for p in range(1,37) if p not in S]
Bk=[b for i,b in enumerate(B) if i!=drop]
n=0;cl=[]
def nv():
    global n;n+=1;return n
x={(i,p):nv() for i in range(len(Bk)) for p in O}
def exactly(vs,k):
    # sequential counter: s[j][c] = among first j vars, at least c true
    m=len(vs); s=[[nv() for c in range(k+2)] for j in range(m+1)]
    for j in range(m+1): cl.append([s[j][0]])
    for c in range(1,k+2): cl.append([-s[0][c]])
    for j in range(1,m+1):
        v=vs[j-1]
        for c in range(1,k+2):
            cl.append([-s[j-1][c],s[j][c]])
            cl.append([-v,-s[j-1][c-1],s[j][c]])
            cl.append([v,s[j-1][c],-s[j][c]])
            cl.append([-s[j-1][c-1],-s[j-1][c] if False else -s[j][c],s[j-1][c],v]) if False else None
            cl.append([-s[j][c],s[j-1][c],s[j-1][c-1]])
    cl.append([s[m][k]]); cl.append([-s[m][k+1]])
for i,b in enumerate(Bk):
    tr=[p for p in b if p in S]; exactly([x[i,p] for p in O],6-len(tr))
random.seed(seed); fixed=set(random.sample(range(len(Bk)),nfix))
for i in fixed:
    for p in O: cl.append([x[i,p] if p in Bk[i] else -x[i,p]])
for c in S:
    for p in O: cl.append([x[i,p] for i,b in enumerate(Bk) if c in b])
for p,q in itertools.combinations(O,2):
    zs=[]
    for i in range(len(Bk)):
        z=nv();cl+= [[-z,x[i,p]],[-z,x[i,q]]];zs.append(z)
    cl.append(zs)
for p,q in itertools.combinations(sorted(S),2):
    if not any(p in b and q in b for b in Bk): cl.append([])

# --- gen3 additions ---
# (a) lex symmetry break among non-fixed blocks with identical trace on S (they are interchangeable)
grp=collections.defaultdict(list)
for i,b in enumerate(Bk):
    if i not in fixed: grp[tuple(sorted(p for p in b if p in S))].append(i)
for g in grp.values():
    for a,b2 in zip(g,g[1:]):
        # x[a] >=lex x[b2] over O, via prefix-equal chain
        e=nv(); cl.append([e])  # e0 = true (prefix equal)
        for p in O:
            xa,xb=x[a,p],x[b2,p]
            cl.append([-e,xa,-xb]) if False else None
            cl.append([-e,xa,-xb])          # if equal so far, not (xa=0,xb=1)
            ne=nv()                         # ne = e and (xa==xb)
            cl.append([-ne,e]); cl.append([-ne,xa,-xb]); cl.append([-ne,-xa,xb])
            cl.append([ne,-e,xa,xb]); cl.append([ne,-e,-xa,-xb])
            e=ne
# (b) each free point has degree >=7 (35 other points / 5 per block)
for p in O:
    vs=[x[i,p] for i in range(len(Bk))]
    # at least 7: sequential counter
    m=len(vs); s=[[nv() for c in range(8)] for j in range(m+1)]
    for j in range(m+1): cl.append([s[j][0]])
    for c in range(1,8): cl.append([-s[0][c]])
    for j in range(1,m+1):
        for c in range(1,8):
            cl.append([-s[j][c],s[j-1][c],s[j-1][c-1]]); cl.append([-s[j][c],s[j-1][c],vs[j-1]])
    cl.append([s[m][7]])
print("p cnf",n,len(cl));print("\n".join(" ".join(map(str,c))+" 0" for c in cl))
