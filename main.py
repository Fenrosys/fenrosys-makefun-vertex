import os
import sys
sys.setrecursionlimit(100000)

def cover(n, adj):
    if n == 0:
        return 0
    # components
    seen = [False]*n
    total = 0
    for s in range(n):
        if seen[s]:
            continue
        stack=[s]; seen[s]=True; comp=[]
        while stack:
            x=stack.pop(); comp.append(x)
            for y in adj[x]:
                if not seen[y]:
                    seen[y]=True; stack.append(y)
        if len(comp)==1:
            continue
        idx={v:i for i,v in enumerate(comp)}
        sub=[0]*len(comp)
        for v in comp:
            m=0
            for y in adj[v]:
                m|=1<<idx[y]
            sub[idx[v]]=m
        total+=cover_conn(len(comp), sub)
    return total

def cover_conn(n, adj):
    # Exact branch-and-bound: take max-degree v, or all its neighbours.
    full=(1<<n)-1
    # greedy upper bound
    alive=full; ub=0
    while True:
        bv=-1; bd=0
        m=alive
        while m:
            l=m&-m; i=l.bit_length()-1; m^=l
            d=(adj[i]&alive).bit_count()
            if d>bd: bd=d; bv=i
        if bd==0: break
        ub+=1; alive&=~(1<<bv)
    best=[ub]
    def lb(alive):
        used=0; c=0; m=alive
        while m:
            l=m&-m; i=l.bit_length()-1; m^=l
            if (used>>i)&1: continue
            nb=adj[i]&alive&~used
            if nb:
                j=(nb&-nb).bit_length()-1
                used|=(1<<i)|(1<<j); c+=1
        return c
    def dfs(alive, chosen):
        if chosen>=best[0]: return
        while True:
            forced=-1; m=alive
            while m:
                l=m&-m; i=l.bit_length()-1; m^=l
                nb=adj[i]&alive
                if nb and nb&(nb-1)==0:
                    forced=nb.bit_length()-1; break
            if forced<0: break
            chosen+=1
            if chosen>=best[0]: return
            alive&=~(1<<forced)
        # max degree vertex
        v=-1; dv=0; m=alive
        while m:
            l=m&-m; i=l.bit_length()-1; m^=l
            d=(adj[i]&alive).bit_count()
            if d>dv: dv=d; v=i
        if dv==0:
            best[0]=chosen; return
        if chosen+lb(alive)>=best[0]: return
        dfs(alive&~(1<<v), chosen+1)
        nb=adj[v]&alive
        if chosen+dv<best[0]:
            dfs(alive&~nb&~(1<<v), chosen+dv)
    dfs(full,0)
    return best[0]

def solve(data):
    nums=list(map(int,data.split()))
    if not nums: return ""
    it=iter(nums); t=next(it); out=[]
    for _ in range(t):
        n=next(it); mm=next(it)
        adj=[set() for _ in range(n)]
        for _ in range(mm):
            u=next(it); v=next(it)
            if u!=v:
                adj[u].add(v); adj[v].add(u)
        out.append(str(cover(n,adj)))
    return "\n".join(out)+"\n"

def main():
    if os.path.isdir("/input"):
        files=sorted(f for f in os.listdir("/input") if f.endswith(".in"))
        if files:
            os.makedirs("/output",exist_ok=True)
            for name in files:
                with open(os.path.join("/input",name),"rb") as fh:
                    r=solve(fh.read())
                with open(os.path.join("/output",name[:-3]+".out"),"w") as fh:
                    fh.write(r)
            return
    sys.stdout.write(solve(sys.stdin.buffer.read()))

if __name__=="__main__":
    main()
