"""Worst triple-blocked set at level 3 (notes/lonely-runner/enumfree17b.md, section 2).

Delta3(3) = max |T(F,e)| (folded) over three coordinates F with residues
e in {1,2}: the times blocked at shifts 0, 1, 2 by three distinct coordinates
(Lemma Z, part 2).  One class is taken to be 1 (unit action) and its residue
1 (global sign).  Prints the maximum, a maximiser and the distribution.
Usage: python3 delta3.py p
"""
import sys,itertools,collections
p=int(sys.argv[1]); h=(p-1)//2; P=3*p
# unfolded a in 1..p-1 ; B[s][(v,e)] bitmask of a blocked at shift s
def blk(a,v,e,s):
    x=(3*a*v+p*s*e)%P; return 18*min(x,P-x)<P
B={}
for v in range(1,h+1):
    for e in (1,2):
        B[(v,e)]=[sum(1<<a for a in range(1,p) if blk(a,v,e,s)) for s in range(3)]
pc=lambda x: bin(x).count('1')
def T(F):
    t=0
    for perm in itertools.permutations(range(3)):
        m=(1<<p)-2
        for s in range(3): m&=B[F[perm[s]]][s]
        t|=m
    return pc(t)//2   # folded
best=0;arg=None;dist=collections.Counter()
for y in range(1,h+1):
    for z in range(y,h+1):
        for e in itertools.product((1,2),repeat=3):
            if e[0]==2: continue   # global sign
            c=T(((1,e[0]),(y,e[1]),(z,e[2])))
            dist[c]+=1
            if c>best: best=c;arg=((1,e[0]),(y,e[1]),(z,e[2]))
print('p',p,'Delta3(3)=',best,arg,'dist',sorted(dist.items())[:12])
