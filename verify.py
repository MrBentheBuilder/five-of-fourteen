"""Independent reconstruction from the suffix strings and mathematical recipe.
Run python verify.py in the supplement. Requires Python >= 3.10.
Uses integers as truth tables, without importing the supplied generator.
"""
from pathlib import Path
from itertools import combinations
import re
if not __debug__: raise RuntimeError("Assertions must be enabled")
ROOT=Path(__file__).resolve().parent
def read(f): return (ROOT/f).read_text(encoding='utf8')
def parse(s): return [tuple(map(int,item.split(':'))) for item in s.split()]
def seq(g):return ' '.join('%d:%d'%e for e in g)
suffix={int(k):parse(v) for k,v in re.findall(r'(\d+): parse\("([0-9: ]+)"\)',read('verify_selectors.py'))}
def directed_pairing(n,full):
    if not full: A,B,K=list(range((n-8)//2)),list(range(7,7+(n-7)//2)),18
    elif n<15:A,B,K=[0,1],[2,4,5,7,8][:n-9],140
    elif n==15:A,B,K=[0,1,2],[5,7,8,9],15
    elif n==16:A,B,K=[0,1],[2,4,5,7,8,9],16
    else:A,B,K=[2],list(range(3,n//2+2)),20*((n+1)//2)
    p,q=(3,6) if n<=16 else (0,1)
    w=n-len(A+B)+2
    a=[p]+list(range(w,w+len(A)-1))
    b=[q]+list(range(w+len(A)-1,n))
    first=list(zip(a+b,A+B,strict=True))
    second=[]
    def reduce_group(v):
        if len(v)==1:return v
        l=reduce_group(v[:len(v)//2]);r=reduce_group(v[len(v)//2:])
        second.append((r[0],l[0]))
        tails=l[1:]+r[1:]
        if len(tails)==2:second.append((tails[1],tails[0]))
        if tails:second.append((tails[0],r[0]))
        return [l[0],r[0]]
    u,v=reduce_group(a),reduce_group(b)
    if len(u)==2:second.append((u[1],q))
    if len(v)==2:second.append((v[1],p))
    return first,second,suffix[K],w,p,q,A,B
def masks(n,t):
    for c in combinations(range(n),t):yield sum(1<<j for j in c)
def run(x,g):
    for i,j in g:
        if x>>i&1 and not x>>j&1: x^=1<<i|1<<j
    return x
def normalize(n,g):
    at=list(range(n));out=[]
    for i,j in g:
        at[i],at[j]=sorted([at[i],at[j]])
        out.append((at[i],at[j]))
    return out,at
def layers(n,g):
    levels=[0]*n;rows=[]
    for i,j in g:
        assert 0<=i<j<n
        h=max(levels[i],levels[j]);levels[i]=levels[j]=h+1
        if h==len(rows):rows.append([])
        rows[h].append((i,j))
    return rows
def histories(n,g):return [[e for e in g if x in e] for x in range(n)]
def verify(n,g,t=5):
    # In column j the truth table alternates runs of 2**j zeros and ones.
    # Construct by doubling, independently count the correct number of ones by ripple carry.
    one=(1<<(1<<n))-1
    cols=[]
    for j in range(n):
        h=1<<j
        v=(1<<h)-1
        while 2*h<(1<<n): v|=v<<(2*h);h*=2
        cols.append(one^v)
    count=[0]*(n.bit_length())
    for c in cols:
        for j,b in enumerate(count):
            count[j],c=b^c,b&c
        assert not c
    expect=0
    for k in range(t,n+1):
        keep=one
        for j,b in enumerate(count):keep&=b if k>>j&1 else one^b
        expect|=keep
    for i,j in g:
        assert 0<=i<j<n
        cols[i],cols[j]=cols[i]&cols[j],cols[i]|cols[j]
    below=0;above=one
    for c in cols[:-t]:below|=c
    for c in cols[-t:]:above&=c
    assert not below & (one^above) and above==expect
    assert sum(c.bit_count() for c in cols)==n*(1<<(n-1))
    return len(layers(n,g))
def audit(n,full):
    first,second,last,w,p,q,A,B=directed_pairing(n,full)
    r=len(first);lows=sum(1<<i for i,j in first);pairports=[c for pair in first for c in pair]
    assert len(set(pairports))==2*r and len(second)==2*r-4
    assert all(lows>>i&1 and lows>>j&1 for i,j in second)
    for i in range(1<<r):
        inp=sum(1<<x for h,(x,y) in enumerate(first) if i>>h&1)
        z=run(inp,second)
        assert (z>>p&1)+(z>>q&1)==min(2,i.bit_count())
        if i.bit_count()==1:assert z==1<<(p if i.bit_length()<=len(A) else q)
    reach={run(m,first+second) for m in masks(n,5)}
    aw=sum(1<<x for x in A);bw=sum(1<<x for x in B)
    def ok(x):
        a,b=x>>p&1,x>>q&1
        if a and b:return (x&(aw|bw)).bit_count()>=2
        return bool((not a or x&aw) and (not b or x&bw))
    assert reach=={x for x in masks(w,5) if ok(x)}
    assert {run(x,last) for x in reach}=={31<<(w-5)}
    assert all(0<=i<j<w for i,j in last)
    out,at=normalize(n,first+second+last)
    assert sorted(at[w-5:w])==list(range(n-5,n))
    return out,len(reach),len(A),len(B)
def dual(n,g):return [(n-1-j,n-1-i) for i,j in g]
def main():
    import extend
    blocks=re.findall(r'\\begin\{verbatim\}(.*?)\\end\{verbatim\}',read('Selectors.tex'),re.S)
    printed14,control,printed20,h=map(parse,blocks[:4])
    assert h==extend.H==audit(13,False)[0][1:]
    assert len(printed14)==32 and len(control)==16 and len(printed20)==51 and len(h)==28
    assert [verify(14,printed14),verify(14,dual(14,printed14),9),verify(20,printed20)]==[12,12,20]
    rows=[parse(line) for line in blocks[0].splitlines() if line.strip()]
    assert len(rows)==12
    assert all(len({i for pair in row for i in pair})==2*len(row) for row in rows)
    assert [x for x in masks(9,5) if run(x,control)!=31<<4]==[31]
    print('Printed witnesses and 16-gate control PASS')
    total=0
    raw=read('networks.txt').strip().split('\n\n')
    assert len(raw)==15
    depths=[8,10,10,12,13,12,14,15,14,15,15,18,20,18,18]
    for j,block in enumerate(raw):
        header,line=block.splitlines()
        n=int(header.split()[0][2:])
        assert n==[10,11,12,13,13,14,14,15,16,17,18,19,20,21,22][j]
        full=j in (4,6) or n>=15
        if n<=20:
            g,num,a,b=audit(n,full)
            assert f'pairs={a+b} ' in header
            if n==14 and not full:assert histories(n,g)==histories(n,printed14)
            if n==20:assert g==printed20
        else:
            g,d=extend.build(n)
            assert d==18
            w,p,q,lone,tail=extend.model(n)
            assert (w,p,q,lone,tail)==(13,0,2,3,h)
            bad=[m for m in masks(w,5) if run(m,h)!=31<<8]
            assert len(bad)==18 and all(m&13==1 for m in bad)
            a,b=1,n//2-1
            num=sum(m&13!=1 for m in masks(w,5))
            assert num==1077
        assert seq(g)==line and len(g)==3*n-10+int(full)
        depth=verify(n,g)
        assert verify(n,dual(n,g),n-5)==depth==depths[j]
        assert header.endswith(f'size={len(g)} depth={depth}')
        assert not full or a+b==n//2
        total+=1<<n
        print(n,'split',a,b,'size',len(g),'depth',depth,'patterns',num,'inputs',1<<n,'and dual PASS')
    assert total==8412160
    print('Total',total,'forward and',total,'dual. PASS')
if __name__=='__main__':main()
