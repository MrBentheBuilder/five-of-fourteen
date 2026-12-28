"""Cross-check the 15 finite obstructions in SiliconRaven/top-k-networks
paper/main.tex, commit 305a6eb98a9571ee44e6eddb5c26d8996b05fc14.
This only checks the finite instances, not the reduction or the Lean build.
Uses breadth-first search over sets of rows up to a wire permutation.
Every pair is tried. Additional zero columns are unnecessary since comparing
with an always-zero wire only permutes two columns.
"""
from itertools import combinations
if not __debug__:raise RuntimeError('Use assertions')
def key(f,n):
    order=sorted(range(n),key=lambda i:tuple((x>>i)&1 for x in sorted(f)))
    return tuple(sorted(sum((x>>j&1)<<k for k,j in enumerate(order)) for x in f))
def check(f,b):
    n=max(f).bit_length()
    frontier={key(f,n)}
    seen=set(frontier)
    for d in range(b+1):
        new=set()
        for s in frontier:
            support=0
            for x in s:support|=x
            if support.bit_count()<=4:return (True,d,len(seen))
            if d==b or support.bit_count()-4>b-d:continue
            for i,j in combinations([1<<a for a in range(n)],2):
                k=key({x^i^j if x&i and not x&j else x for x in s},n)
                if k not in seen:new.add(k)
        seen.update(new)
        frontier=new
    return (False,b,len(seen))
a=[15,23,39,25,41,49];b=[15,23,39,25,43,51]
c=[15,49,29,27,23,45,43,39]
h=[71,75,83,99]
all4=[x for x in range(64) if x.bit_count()==4]
tests=[(a,3),(b,3),([15,23,39,27,45,54],4),(a+[27,29,43,45],4),
 (b+[27,29],4),(b+[45,53],4),(a+h,5),(b+h,5),(b+[71,77,85],5),
 ([15,51,29,27,23,46,43,39],5),(c,4),(c+[51,53,57],5),(c+h,6),
 (all4,7),([x for x in all4 if not x&32 or x&1],6)]
for j,(rows,budget) in enumerate(tests):
    result=check(rows,budget)
    print(j,rows,'feasible,budget,states',result)
    assert not result[0]
for rows,budget in [(a,4),(b,4),(all4,8)]:
    result=check(rows,budget)
    print('control',rows,result)
    assert result[0]
