import sys,itertools,random
from pysat.card import CardEnc, EncType
from pysat.formula import CNF
from pysat.solvers import Cadical153
seed=int(sys.argv[1]); out=sys.argv[2]
cells=[(i,j) for i in range(6) for j in range(6) if i!=j]
n=30
def gen(seed):
  random.seed(seed)
  def v(p,a,c): return 1+(p*2+a)*6+c
  top=n*12; cl=[]
  for p in range(n):
    for a in range(2):
      cl.append([v(p,a,c) for c in range(6)])
      for c,d in itertools.combinations(range(6),2): cl.append([-v(p,a,c),-v(p,a,d)])
  for a in range(2):
    for c in range(6):
      e=CardEnc.equals([v(p,a,c) for p in range(n)],bound=5,top_id=top,encoding=EncType.seqcounter)
      top=max(top,e.nv); cl+=e.clauses
  for p,q in itertools.combinations(range(n),2):
    if cells[p][0]==cells[q][0] or cells[p][1]==cells[q][1]:
      for c in range(6):
        for a in range(2): cl.append([-v(p,a,c),-v(q,a,c)])
    for c in range(6):
      for d in range(6): cl.append([-v(p,0,c),-v(q,0,c),-v(p,1,d),-v(q,1,d)])
  random.shuffle(cl)
  s=Cadical153(bootstrap_with=cl)
  assert s.solve()
  m=set(x for x in s.get_model() if x>0)
  return [[c for a in range(2) for c in range(6) if v(p,a,c) in m] for p in range(n)]
cls=gen(seed)
# points: O = 0..29, y1=30,y2=31
seedblocks=[]
for r in range(6): seedblocks.append([p for p in range(n) if cells[p][0]==r])
for c in range(6): seedblocks.append([p for p in range(n) if cells[p][1]==c])
for a in range(2):
  for c in range(6): seedblocks.append([p for p in range(n) if cls[p][a]==c])
cov=set()
for b in seedblocks:
  assert len(b)==5
  for x,y in itertools.combinations(b,2): assert (x,y) not in cov; cov.add((x,y))
need=[(x,y) for x,y in itertools.combinations(range(32),2) if (x,y) not in cov and (x,y)!=(30,31)]
print(len(need),'pairs to cover')
NB=20
def X(b,p): return 1+b*32+p
top=NB*32; cl=[]
for b in range(NB):
  e=CardEnc.equals([X(b,p) for p in range(32)],bound=6,top_id=top,encoding=EncType.seqcounter); top=max(top,e.nv); cl+=e.clauses
for x,y in need:
  zs=[]
  for b in range(NB):
    top+=1; z=top; zs.append(z); cl+=[[-z,X(b,x)],[-z,X(b,y)]]
  cl.append(zs)
# degree: point needs >=7 total blocks; O has 4 seed -> >=3 ; y>=7
for p in range(32):
  need_d=3 if p<30 else 7
  e=CardEnc.atleast([X(b,p) for b in range(NB)],bound=need_d,top_id=top,encoding=EncType.seqcounter); top=max(top,e.nv); cl+=e.clauses
f=CNF(from_clauses=cl); f.to_file(out)
