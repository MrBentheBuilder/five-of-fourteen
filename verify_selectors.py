"""Python 3.10+. Generate and exhaustively verify the networks in the note."""
from itertools import combinations

def parse(s):
    return [tuple(map(int, p.split(':'))) for p in s.split()]

S = {
    200: parse("5:9 4:10 3:7 1:2 4:5 9:10 5:9 0:1 3:11 0:3 9:11 1:4 4:7 7:10 4:9 3:5 2:11 7:9 5:6 6:9 2:6 2:5 5:7 7:8 6:7"),
    180: parse("1:2 8:10 6:9 5:7 7:9 0:6 1:7 1:8 2:9 5:6 6:10 2:10 5:8 3:6 4:7 0:8 6:7 3:4 4:6 4:8 2:6 2:8"),
    140: parse("1:6 2:4 1:2 3:5 2:8 5:8 1:3 4:7 0:2 4:5 2:7 2:5 2:6 0:4 2:3 3:4"),
    18: parse("5:6 0:1 3:4 4:7 8:9 2:6 1:6 3:5 1:4 1:8 7:9 2:7 0:2 2:8 4:7 4:5 2:5 4:8"),
    15: parse("8:9 4:8 7:9 3:5 3:4 0:6 0:7 1:2 4:7 5:9 2:7 0:1 2:8 6:8 5:6 1:4 2:6 2:5 4:5"),
    16: parse("4:8 0:8 2:4 1:6 0:1 0:2 6:8 1:5 3:9 6:9 6:7 2:3 4:9 3:4 4:7 1:3 4:5 3:6 4:6")
}

def configuration(n,full=False):
    # w, p, q, A, B, suffix key
    if n in (13,14) and full:
        return 9,3,6,[0,1],[2,4,5,7,8][:n-9],140
    if n<=14:
        r=n-8
        return 10,3,6,[0,1,2][:r//2],[7,8,9][:(r+1)//2],18
    if n==15:
        return 10,3,6,[0,1,2],[5,7,8,9],15
    if n==16:
        return 10,3,6,[0,1],[2,4,5,7,8,9],16
    w=(n+1)//2+2
    return w,0,1,[2],list(range(3,w-n%2)),(w-2)*20

def build(n,full=False):
    w,p,q,A,B,key=configuration(n,full)
    gates=[]
    extra=iter(range(w,n))
    def group(high,winner):
        low=[winner]+[next(extra) for _ in high[1:]]
        gates.extend(zip(low,high))
        return low
    a,b=group(A,p),group(B,q)
    def best_two(v):
        # v[0] receives the winner. Return the runner-up's port.
        if len(v)==1:
            return None
        h=len(v)//2
        left,right=best_two(v[:h]),best_two(v[h:])
        gates.append((v[h],v[0]))
        if left is not None and right is not None:
            gates.append((right,left))
        other=left if left is not None else right
        if other is not None:
            gates.append((other,v[h]))
        return v[h]
    u,v=best_two(a),best_two(b)
    if u is not None:
        gates.append((u,q))
    if v is not None:
        gates.append((v,p))
    assert len(gates)==3*(n-w+2)-4
    gates.extend(S[key])
    # Untangle directed gates. No swaps or other operations in the result.
    pos = list(range(n))
    result = []
    for i,j in gates:
        lo,hi = sorted((pos[i],pos[j]))
        result.append((lo,hi))
        pos[i],pos[j] = lo,hi
    assert sorted(pos[w-5:w]) == list(range(n-5,n))
    return result

def check(n,c,full=False):
    assert len(c) == 3*n-10+(n>=15 or full)
    depth = [0]*n
    for i,j in c:
        assert 0<=i<j<n
        depth[i]=depth[j]=1+max(depth[i],depth[j])
    for x in range(1<<n):
        y = x
        for i,j in c:
            if (y>>i)&1 and not (y>>j)&1:
                y ^= (1<<i)|(1<<j)
        if (y>>(n-5)).bit_count() != min(5,x.bit_count()):
            raise ValueError((n,x,y))
    print(f'n={n} size={len(c)} depth={max(depth)} passed={1<<n}')
    print(' '.join(f'{i}:{j}' for i,j in c))

def suffix_check(n,full):
    w,p,q,A,B,key=configuration(n,full)
    count=0
    for ones in combinations(range(w),5):
        z=set(ones)
        if p in z and q not in z and not z.intersection(A):
            continue
        if q in z and p not in z and not z.intersection(B):
            continue
        if {p,q} <= z and len(z.intersection(A+B)) < 2:
            continue
        count+=1
        bits=[int(i in z) for i in range(w)]
        for i,j in S[key]:
            bits[i],bits[j]=sorted((bits[i],bits[j]))
        assert bits==[0]*(w-5)+[1]*5
    print(f'Suffix {key} passed {count} admissible patterns')

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Run without -O")
    for n in range(10,21):
        for full in ([False,True] if n in (13,14) else [False]):
            suffix_check(n,full)
            check(n,build(n,full),full)
