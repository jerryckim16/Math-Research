"""Local-search upper bounds for delta(s), the least number of folded times that s classes miss
(notes/lonely-runner/enumfree17b.md, section 4).  Heuristic: an upper bound only.
Usage: python3 delta_ls.py p
"""
import random,sys
p=int(sys.argv[1]); h=(p-1)//2
def fold(x): x%=p; return min(x,p-x)
N=[0]*(h+1)
for v in range(1,h+1):
    for a in range(1,h+1):
        if 18*fold(a*v)<p: N[v]|=1<<a
full=sum(1<<a for a in range(1,h+1))
pc=lambda x: bin(x).count('1')
def miss(Z):
    c=0
    for v in Z: c|=N[v]
    return pc(full&~c)
random.seed(1)
for s in (15,14,13,12,11,10):
    best=10**9
    for trial in range(40):
        Z=random.sample(range(1,h+1),s); cur=miss(Z)
        for it in range(3000):
            i=random.randrange(s); v=random.randint(1,h)
            if v in Z: continue
            Z2=Z[:]; Z2[i]=v; m=miss(Z2)
            if m<=cur: Z,cur=Z2,m
        best=min(best,cur)
    print('p',p,'s',s,'local-search min miss',best,flush=True)
