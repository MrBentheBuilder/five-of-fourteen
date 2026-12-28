"""Construct new larger networks. Standalone -- no input files needed."""
from itertools import combinations
from pathlib import Path
if not __debug__: raise RuntimeError("Run with assertions enabled")
def parse(s): return [tuple(map(int,p.split(':'))) for p in s.split()]
def fmt(g):return ' '.join(f'{i}:{j}' for i,j in g)
H=parse('1:10 6:7 8:11 9:12 0:1 8:9 6:9 6:8 0:9 1:8 5:9 3:10 4:8 7:8 11:12 2:9 9:10 4:5 7:9 7:11 8:12 2:8 2:3 3:11 8:9 5:8 3:8 5:11')
def bits(m,k):
    for xs in combinations(range(m),k):yield sum(1<<x for x in xs)
def move(x,net):
    for i,j in net:
        if x & (1<<i) and not x & (1<<j):x^=(1<<i)|(1<<j)
    return x
def reduce2(L,net):
    if len(L)==1:return (L[0],None)
    s=len(L)//2
    x,u=reduce2(L[:s],net)
    y,v=reduce2(L[s:],net)
    net.append((y,x))
    if u!=None and v!=None:net.append((v,u))
    z=u if u!=None else v
    if z!=None:net.append((z,y))
    return x,y
def model(n):
    assert n in (21,22)
    return 13,0,2,3,H
def build(n):
    w,p,q,a,tail=model(n)
    r=n//2
    B=[v for v in range(w) if v not in (p,q,a)][:r-1]
    b=[q]+list(range(w,n))
    first=[(p,a)]+list(zip(b,B,strict=True))
    pref=[]
    x,y=reduce2(b,pref)
    assert x==q
    pref.append((y,p))
    assert len(pref)==2*r-4
    for m in range(1<<r):
        z=sum(1<<i for j,(i,_) in enumerate(first) if m>>j&1)
        out=move(z,pref)
        assert ((out>>p)&1)+((out>>q)&1)==min(2,m.bit_count())
        if m.bit_count()==1:assert out==1<<(p if m==1 else q)
    pos=list(range(n));res=[];dep=[0]*n
    for i,j in first+pref+tail:
        lo,hi=sorted((pos[i],pos[j]))
        pos[i],pos[j]=lo,hi
        res.append((lo,hi))
        dep[lo]=dep[hi]=max(dep[lo],dep[hi])+1
    assert set(pos[w-5:w])==set(range(n-5,n))
    assert len(res)==3*n-9
    return res,max(dep)
def main():
    out=[]
    for n in (21,22):
        w,p,q,a,tail=model(n)
        bad=[m for m in bits(w,5) if move(m,tail)!=31<<(w-5)]
        assert all(m>>p&1 and not m>>q&1 and not m>>a&1 for m in bad)
        print('suffix',w,'failures',len(bad),bad)
        g,d=build(n)
        N=0
        for m in bits(n,5):
            assert move(m,g)==31<<(n-5)
            N+=1
        print(n,len(g),d,N,'PASS')
        out.append(f'n={n} size={len(g)} depth={d}\n'+fmt(g))
    print('\n\n'.join(out))
    if '--write' in __import__('sys').argv:Path(__file__).with_name('larger.txt').write_text('\n\n'.join(out)+'\n',encoding='ascii')
if __name__=='__main__':main()
