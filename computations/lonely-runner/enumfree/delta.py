"""Worst defect sizes at level 2 (notes/lonely-runner/enumfree17b.md, section 2).

Delta2(f) = max |D(O)| over f-sets O of classes, D(O) = N(O) & H(O) (Lemma Z).
By the unit action one class of O may be taken to be 1.  Prints Delta2(2) with
the distribution of |D(1,y)|, and Delta2(3) with a maximiser.
Usage: python3 delta.py p
"""
import sys,itertools
p=int(sys.argv[1]); h=(p-1)//2
def fold(x): x%=p; return min(x,p-x)
N=[0]*(h+1); Hm=[0]*(h+1)
for v in range(1,h+1):
    for a in range(1,h+1):
        if 18*fold(a*v)<p: N[v]|=1<<a
        if 9*abs((2*a*v)%(2*p)-p)<p: Hm[v]|=1<<a
pc=lambda x: bin(x).count('1')
# level 2: D(O) = N(O) & H(O) (since N(x)&H(x)=0 for same x)
def D(O):
    n=0;hh=0
    for v in O: n|=N[v]; hh|=Hm[v]
    return n&hh
best2=max(pc(D((1,y))) for y in range(1,h+1))
print('p',p,'h',h,'m',pc(N[1]),'|H(1)|',pc(Hm[1]))
print('Delta2(2)=',best2, 'dist', sorted(__import__('collections').Counter(pc(D((1,y))) for y in range(2,h+1)).items()))
b3=0;arg=None
for y in range(1,h+1):
    for z in range(y,h+1):
        c=pc(D((1,y,z)))
        if c>b3: b3=c;arg=(1,y,z)
print('Delta2(3)=',b3,arg)
