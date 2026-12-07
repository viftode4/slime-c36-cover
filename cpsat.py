import sys,itertools
from ortools.sat.python import cp_model
rec,d,tl=sys.argv[1],int(sys.argv[2]),float(sys.argv[3])
B=[list(map(int,l.split())) for l in open(rec) if len(l.split())==6]
Bk=[b for i,b in enumerate(B) if i!=d]; nb=len(Bk)  # 45 blocks, all free
m=cp_model.CpModel()
x={(i,p):m.NewBoolVar(f"x{i}_{p}") for i in range(nb) for p in range(1,37)}
for i in range(nb): m.Add(sum(x[i,p] for p in range(1,37))==6)
for p in range(1,37): m.Add(sum(x[i,p] for i in range(nb))>=7)
for p,q in itertools.combinations(range(1,37),2):
    zs=[]
    for i in range(nb):
        z=m.NewBoolVar("");m.AddBoolAnd([x[i,p],x[i,q]]).OnlyEnforceIf(z);m.AddBoolOr([x[i,p].Not(),x[i,q].Not()]).OnlyEnforceIf(z.Not());zs.append(z)
    m.AddBoolOr(zs)
# symmetry: block 0 = {1..6}; blocks lex-ordered by smallest point then
for p in range(1,7): m.Add(x[0,p]==1)
for i in range(1,nb-1):
    m.Add(sum(x[i,p]*(1<<(36-p)) for p in range(1,37))>=sum(x[i+1,p]*(1<<(36-p)) for p in range(1,37)))
s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4; s.parameters.symmetry_level=2
r=s.Solve(m); print("s",s.StatusName(r))
if r in (cp_model.OPTIMAL,cp_model.FEASIBLE):
    for i in range(nb): print(*[p for p in range(1,37) if s.Value(x[i,p])])
