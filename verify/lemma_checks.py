"""Exact sanity checks for the elementary subdivision lemma, its dual, and the constants of the k<=7 theorem."""
import random
from fractions import Fraction as F
from verify_tw3 import network
rnd=random.Random(2);wS=wP=F(9);n=0
while n<600:
    V=rnd.randint(2,5);E=[(a,b) for a in range(V) for b in range(a) for _ in range(rnd.choice((0,1,2,2)))]
    if len(E)>13: continue
    r=network(1,V,E).get((0,),(0,0,0))
    if r[2]==0 or r[1]==0: continue           # keep connected bridgeless H; terminals 0,1
    q=[0 if x==1 else max(x-1,0) for x in range(V)]; a1,d1,s1=network(1,V-1,[(q[a],q[b]) for a,b in E])[(0,)]
    a,d,s=r;n+=1;rho=lambda A,D,B:F(A*D,B*B)
    H=rho(a,d,s);S=rho(3*a+a1,d+d1,2*s+s1);P=rho(a+a1,d+3*d1,s+2*s1)
    assert S>=F(16,17)*min(H,P); wS=min(wS,S/min(H,P))
    if (1,0) not in E: assert P>=F(16,17)*min(rho(a1,d1,s1),S); wP=min(wP,P/min(rho(a1,d1,s1),S))
print('subdivision lemma and dual hold on',n,'random (H,x,y); worst ratios',float(wS),float(wP))
c=F(36,25);k=0
while c*F(16,17)**k>1: k+=1
print('(36/25)(16/17)^(k-1)>1 holds for k <=',k)
f=lambda l:F((2**(l+1)-2)*2*3**(l-1)*16,(2**l)**2*(l+3)**2)
print('one-S cycles:',[round(float(f(l)),4) for l in range(2,8)],all(f(l+1)>f(l) for l in range(2,200)))
