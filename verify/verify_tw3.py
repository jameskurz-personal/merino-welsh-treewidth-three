#!/usr/bin/env python3
"""Exact verifier for: every loopless bridgeless multigraph G of treewidth <= 3 satisfies T_G(2,0)T_G(0,2) >= T_G(1,1)^2.
Pure standard library, integers/Fractions only.  Shares no code with the certificate generator.
usage: verify_tw3.py links | small | pieces SHARD NSHARDS | xcheck      (exit status 0 = all assertions hold)"""
import sys, os, json, gzip, random, itertools
from fractions import Fraction as F
if not __debug__: sys.exit('run without -O: the checks are assertions')
HERE=os.path.dirname(os.path.abspath(__file__))
# ---------------------------------------------------------------- Tutte bookkeeping
# axis 0: A=T(2,0)  axis 1: D=T(0,2)  axis 2: B=T(1,1).  T(x,y)=sum_S (x-1)^{k(S)-1}(y-1)^{nullity}
ISO=(1,-1,0); CYC=(-1,1,0)     # factor per terminal-free component / per independent cycle
def canon(l):
    m={};return tuple(m.setdefault(x,len(m)) for x in l)
def merge(p,a,b): return canon([p[a] if x==p[b] else x for x in p])
def network(nterm,nodes,edges):
    """edges between nodes 0..nodes-1 (plain edges). returns {partition of terminals: (A,D,B)} coefficient functional"""
    st={tuple(range(nodes)):(1,1,1)}
    for a,b in edges:
        nw={}
        for p,c in st.items():
            q=nw.get(p,(0,0,0));
            if p[a]==p[b]: nw[p]=tuple(q[i]+c[i]*(1+CYC[i]) for i in range(3))
            else:
                nw[p]=tuple(q[i]+c[i] for i in range(3)); r=merge(p,a,b);q=nw.get(r,(0,0,0));nw[r]=tuple(q[i]+c[i] for i in range(3))
        st=nw
    out={}
    for p,c in st.items():
        iso=len(set(p))-len(set(p[:nterm])); r=canon(p[:nterm]);q=out.get(r,(0,0,0)); out[r]=tuple(q[i]+c[i]*ISO[i]**iso for i in range(3))
    return out
def expand(t,u,v,new):
    if t=='E': return [(u,v)]
    if t=='P': return [(u,v)]*2
    if t=='3': return [(u,v)]*3
    m=new()
    if t=='S': return [(u,m),(m,v)]
    if t=='R': return [(u,m)]*2+[(m,v)]*2
    k=new()
    if t=='T': return [(u,m),(m,v),(u,k),(k,v)]
    if t=='L': return [(u,m),(m,k),(k,v)]
    raise ValueError(t)
COST={'E':1,'P':2,'S':2,'3':3,'L':3,'R':4,'T':4}
def link(t):
    """((o,s) for A, D, B): coefficient when the ends are not joined / joined by the link"""
    c=[2]
    def new(): c[0]+=1;return c[0]-1
    e=expand(t,0,1,new); r=network(2,c[0],e); o=r.get((0,1),(0,0,0)); s=r.get((0,0),(0,0,0)); return tuple((o[i],s[i]) for i in range(3))
LINK={t:link(t) for t in COST}
def corenet(nterm,nodes,links):
    """same as network(), for a core graph whose edges are links"""
    st={tuple(range(nodes)):(1,1,1)}
    for a,b,t in links:
        g=LINK[t];nw={}
        for p,c in st.items():
            q=nw.get(p,(0,0,0))
            if p[a]==p[b]: nw[p]=tuple(q[i]+c[i]*(g[i][0]+CYC[i]*g[i][1]) for i in range(3))
            else:
                nw[p]=tuple(q[i]+c[i]*g[i][0] for i in range(3)); r=merge(p,a,b);q=nw.get(r,(0,0,0));nw[r]=tuple(q[i]+c[i]*g[i][1] for i in range(3))
        st=nw
    out={}
    for p,c in st.items():
        iso=len(set(p))-len(set(p[:nterm])); r=canon(p[:nterm]);q=out.get(r,(0,0,0)); out[r]=tuple(q[i]+c[i]*ISO[i]**iso for i in range(3))
    return out
def rgs(n):
    return sorted({canon(l) for l in itertools.product(range(n),repeat=n)})
P3=rgs(3);P4=rgs(4);I3={p:i for i,p in enumerate(P3)};I4={p:i for i,p in enumerate(P4)}
def vec(d,P): return tuple(tuple(d.get(p,(0,0,0))[i] for p in P) for i in range(3))
def join_table(P):
    n=len(P[0]);ix={p:i for i,p in enumerate(P)};T=[]
    for p in P:
        row=[]
        for q in P:
            r=p
            for i in range(n):
                for j in range(i):
                    if q[i]==q[j] and r[i]!=r[j]: r=merge(r,i,j)
            rk=lambda x:n-len(set(x)); row.append((ix[r],rk(p)+rk(q)-rk(r)))
        T.append(row)
    return T
J3,J4=join_table(P3),join_table(P4)
def conv(x,y,J):
    n=len(J);out=[]
    for i in range(3):
        o=[0]*n;c=(1,CYC[i],CYC[i]**2,CYC[i]**3)
        for a in range(n):
            if x[i][a]:
                Ja=J[a];xa=x[i][a]
                for b in range(n):
                    yb=y[i][b]
                    if yb: k,z=Ja[b]; o[k]+=xa*yb*c[z]
        out.append(tuple(o))
    return tuple(out)
def forget(x):
    """forget terminal 3 of a 4-terminal functional"""
    out=[]
    for i in range(3):
        o=[0]*5
        for a,p in enumerate(P4):
            if x[i][a]: o[I3[canon(p[:3])]]+=x[i][a]*(ISO[i] if p.count(p[3])==1 else 1)
        out.append(tuple(o))
    return tuple(out)
def embed(x,tri):
    out=[]
    for i in range(3):
        o=[0]*15
        for a,p in enumerate(P3):
            l=[10,11,12,13]
            for k,t in enumerate(tri): l[t]=p[k]
            o[I4[canon(l)]]+=x[i][a]
        out.append(tuple(o))
    return tuple(out)
PERMS=list(itertools.permutations(range(3)))
PIX={g:[I3[canon([p[g.index(a)] for a in range(3)])] for p in P3] for g in PERMS}  # new terminal g[i] = old i
def permute(x,g):
    out=[]
    for i in range(3):
        o=[0]*5
        for a in range(5): o[PIX[g][a]]+=x[i][a]
        out.append(tuple(o))
    return tuple(out)
def pmu(mu,g): return tuple(mu[g.index(a)] for a in range(3))
# ---------------------------------------------------------------- generators of the exterior cones
def tutteA(n,ed):  # brute force acyclic orientations
    c=0
    for o in itertools.product((0,1),repeat=len(ed)):
        arcs=[(a,b) if z else (b,a) for (a,b),z in zip(ed,o)];left=set(range(n));ch=True
        while ch:
            ch=False
            for v in list(left):
                if not any(b==v and a in left for a,b in arcs): left.discard(v);ch=True
        c+=not left
    return c
def tutteD(n,ed):  # brute force strongly connected orientations of a connected multigraph
    c=0
    for o in itertools.product((0,1),repeat=len(ed)):
        arcs=[(a,b) if z else (b,a) for (a,b),z in zip(ed,o)];ok=True
        for q in (arcs,[(b,a) for a,b in arcs]):
            s={0};ch=True
            while ch:
                ch=False
                for a,b in q:
                    if a in s and b not in s: s.add(b);ch=True
            ok&=len(s)==n
        c+=ok
    return c
def quotient(p,ed): return [(p[a],p[b]) for a,b in ed]
E3=[(0,1),(0,2),(1,2)]
GA=[]
for k in range(4):
    for ed in itertools.combinations(E3,k): GA.append(tuple(0 if any(a==b for a,b in quotient(p,ed)) else tutteA(max(p)+1,quotient(p,ed)) for p in P3))
def tree_gens():
    # trees carrying labels 0,1,2, unlabelled vertices of degree>=3: point; edge with split i|jk; paths with middle i; tripod
    T=[(1,[],(0,0,0))]+[(2,[(0,1)],tuple(int(j==i) for j in range(3))) for i in range(3)]
    for i in range(3):
        j,k=[x for x in range(3) if x!=i];l=[0]*3;l[j]=1;l[k]=2;T.append((3,[(0,1),(0,2)],tuple(l)))
    T.append((4,[(0,1),(0,2),(0,3)],(1,2,3))); out=[]
    for n,ed,lab in T:
        r=[]
        for p in P3:
            c=list(range(n))
            for i in range(3):
                for j in range(i):
                    if p[i]==p[j]: a,b=c[lab[i]],c[lab[j]];c=[a if x==b else x for x in c]
            q=canon(c); r.append(tutteD(max(q)+1,[(q[a],q[b]) for a,b in ed]))
        out.append(tuple(r))
    return out
GD=tree_gens()
# b-cone: forests of the exterior inducing partition sigma of the terminals; spanning tree of F/pi iff sigma v pi = 1 and ranks add to 2
GB=[tuple(int(J3[s][p][0]==I3[(0,0,0)] and J3[s][p][1]==0) for p in range(5)) for s in range(5)]
dot=lambda x,y:sum(a*b for a,b in zip(x,y))
NETC={}
def comparison(nc,links,mustcover,budget):
    key=(nc,json.dumps(links))
    if key not in NETC:
        assert nc in (0,1)
        f=list(range(4));deg=0;cost=0
        def fd(x):
            while f[x]!=x:x=f[x]
            return x
        for a,b,t in links:
            assert 0<=a<b<3+nc and t in COST; cost+=COST[t]; f[fd(a)]=fd(b); deg+=(b==3)
        assert nc==0 or deg>=3                       # centre has >=3 arms: no new bridge over a connected exterior
        assert len({(a,b) for a,b,_ in links if b==3})==deg
        cov=tuple(any(fd(i)==fd(j) for j in range(3) if j!=i) for i in range(3))
        NETC[key]=(vec(corenet(3,3+nc,links),P3),cost,cov)
    r,cost,cov=NETC[key]; assert cost<=budget and all(c or not m for c,m in zip(cov,mustcover)); return r
def check_cert(T,must,m,cert,Q=10**6):
    sA=[Q*x for x in T[0]];sD=[Q*x for x in T[1]];sB=[-Q*x for x in T[2]]
    for nc,links,u,v,w in cert:
        assert u>=0 and v>=0 and w>=0 and u*v>=w*w
        r=comparison(nc,links,must,m)
        for i in range(5): sA[i]-=u*r[0][i];sD[i]-=v*r[1][i];sB[i]+=w*r[2][i]
    assert all(dot(g,sA)>=0 for g in GA) and all(dot(g,sD)>=0 for g in GD) and all(dot(g,sB)>0 for g in GB)
# ---------------------------------------------------------------- pieces
MULT={'P':2,'S':1,'R':2,'T':2}; IRR=('PPP','PPS','PPR','PRR'); PRS=((0,1),(0,2),(1,2))
def link4(t,i):
    g=LINK[t];l=[0,1,2,3];l[3]=i;out=[]
    for k in range(3):
        o=[0]*15;o[I4[(0,1,2,3)]]=g[k][0];o[I4[canon(l)]]=g[k][1];out.append(tuple(o))
    return tuple(out)
UNIT4=tuple(tuple(int(p==(0,1,2,3)) for p in P4) for _ in range(3))
def star(L): 
    x=UNIT4
    for i,t in enumerate(L): x=conv(x,link4(t,i),J4)
    return (forget(x),tuple(MULT[t] for t in L),sum(COST[t] for t in L))
def candidates():
    """every piece with 1 internal vertex not in IRR, and every minimal piece with >=2 internal vertices"""
    for L in itertools.combinations_with_replacement('PRST',3):
        if ''.join(L) not in IRR: yield star(L),''.join(L)
    ST=[]
    for w in IRR:
        for L in sorted(set(itertools.permutations(w))): ST.append((star(L),''.join(L)))
    assert len(ST)==10
    for (a,da),(b,db) in itertools.product(ST,repeat=2):
        yield (conv(a[0],b[0],J3),tuple(x+y for x,y in zip(a[1],b[1])),a[2]+b[2]),('join',da,db)
    LL=[]
    for L in itertools.product((None,'P','S','R','T'),repeat=3):
        x=UNIT4
        for i,t in enumerate(L):
            if t: x=conv(x,link4(t,i),J4)
        LL.append((L,x,tuple(MULT[t] if t else 0 for t in L),sum(COST[t] for t in L if t)))
    EM=[[(embed(s[0],(3,)+pr),s,d) for s,d in ST] for pr in PRS]
    for ns in (1,2,3):
        for sub in itertools.product(*EM[:ns]):
            x=UNIT4;mu=[0]*3;m=0
            for (e,s,d),(i,j) in zip(sub,PRS): x=conv(x,e,J4);mu[i]+=s[1][1];mu[j]+=s[1][2];m+=s[2]
            for L,y,ml,mc in LL:
                if ns+sum(t is not None for t in L)<3: continue             # centre has torso degree >=3
                tot=tuple(a+b for a,b in zip(mu,ml))
                if 0 in tot: continue                                       # piece must attach to all three terminals
                yield (forget(conv(x,y,J4)),tot,m+mc),(L,tuple(d for _,_,d in sub))
def key(p):
    best=None
    for g in PERMS:
        r=permute(p[0],g);k=(tuple(x for a in r for x in a),tuple(int(x>=3) for x in pmu(p[1],g)),p[2])
        if best is None or k<best[0]: best=(k,r)
    return best
def run_pieces(sh,nsh):
    certs={}
    for f in sorted(os.listdir(HERE)):
        if f.startswith('pieces_'):
            with gzip.open(os.path.join(HERE,f),'rt') as fh: certs.update(json.load(fh))
    seen=set();raw=chk=0
    for p,d in candidates():
        raw+=1;k,r=key(p)
        if k in seen: continue
        seen.add(k)
        if len(seen)%nsh!=sh: continue
        ks=json.dumps([list(k[0]),list(k[1]),k[2]]); assert ks in certs,('missing certificate',d)
        check_cert(r,k[1],k[2],certs[ks]);chk+=1
    print('pieces: raw %d distinct %d, exact certificates checked in this shard %d, stored %d'%(raw,len(seen),chk,len(certs)))
# ---------------------------------------------------------------- 2-terminal (links) and closed cases
def run_links():
    with open(os.path.join(HERE,'links_cert.json')) as fh: J=json.load(fh)
    def par(g,h): return tuple((g[i][0]*h[i][0],g[i][0]*h[i][1]+g[i][1]*h[i][0]+CYC[i]*g[i][1]*h[i][1]) for i in range(3))
    def ser(g,h): return tuple((g[i][0]*h[i][1]+g[i][1]*h[i][0]+ISO[i]*g[i][0]*h[i][0],g[i][1]*h[i][1]) for i in range(3))
    def ev(s):  # parse expression names: e, (x|y), (x.y), O, C -> (coeffs, cost)
        if s=='O': return ((1,0),)*3,0
        if s=='C': return ((0,1),)*3,0
        if s=='e': return LINK['E'],1
        d=0
        for i,c in enumerate(s):
            d+=(c=='(')-(c==')')
            if d==1 and c in '|.': a,ca=ev(s[1:i]);b,cb=ev(s[i+1:-1]);return (par if c=='|' else ser)(a,b),ca+cb
        raise ValueError(s)
    assert par(LINK['E'],LINK['E'])==LINK['P'] and ser(LINK['P'],LINK['P'])==LINK['R'] and par(LINK['S'],LINK['S'])==LINK['T']
    def chk(g,m,cert,noO,noC,z0=1):
        sA=[F(x) for x in g[0]];sD=[F(x) for x in g[1]];sB=[-F(x) for x in g[2]]
        for nm,u,v,w in cert:
            if nm=='kap': continue
            u,v,w=F(u),F(v),F(w);h,c=ev(nm);assert c<=m and u*v>=w*w and min(u,v,w)>=0 and not(noO and nm=='O') and not(noC and nm=='C')
            for i in (0,1): sA[i]-=u*h[0][i];sD[i]-=v*h[1][i];sB[i]+=w*h[2][i]
        assert sA[0]>=0 and sA[0]+sA[1]>=0 and sD[1]>=0 and sD[0]+z0*sD[1]>=0 and sB[0]>0 and sB[1]>0
    n=0
    for a,b in itertools.combinations_with_replacement('PSRT',2):
        for op in '|.':
            if (a+op+b) in ('P.P','S|S'): continue
            g=(par if op=='|' else ser)(LINK[a],LINK[b]); chk(g,COST[a]+COST[b],[c for c in J[a+op+b] if c[0]!='kap'],op=='|',op=='.');n+=1
    chk(LINK['3'],3,[c for c in J['triple bundle'] if c[0]!='kap'],True,False);chk(LINK['L'],3,[c for c in J['3-path'] if c[0]!='kap'],False,True)
    chk(LINK['S'],2,[c for c in J['S z>=2'] if c[0]!='kap'],False,False,2)
    with open(os.path.join(HERE,'torso_cert.json')) as fh: T=json.load(fh)
    t=0
    for tt in itertools.product('PSRT',repeat=5):
        a,b,c,d,e=tt
        if ''.join(sorted((a,c,e))) not in IRR or ''.join(sorted((b,d,e))) not in IRR: continue
        r=corenet(2,4,[(0,2,a),(0,3,b),(1,2,c),(1,3,d),(2,3,e)]);g=tuple((r[(0,1)][i],r[(0,0)][i]) for i in range(3))
        chk(g,sum(COST[x] for x in tt),[c_ for c_ in T[''.join(tt)] if c_[0]!='kap'],True,True);t+=1
    print('links: %d gadget certificates + 3 special, K4-torso certificates %d'%(n,t))
def run_small():
    K=[(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)];mn=None
    for tt in itertools.product('PSRT',repeat=6):
        A,D,B=corenet(1,4,[(a,b,t) for (a,b),t in zip(K,tt)])[(0,)]; assert A*D>B*B; mn=min(mn or F(A*D,B*B),F(A*D,B*B))
    for a,b in itertools.combinations_with_replacement('PSRT',2):
        A,D,B=corenet(1,2,[(0,1,a),(0,1,b)])[(0,)]; assert A*D>B*B
    for k in range(3,60): assert 2*(2**k-2)>k*k      # bundles and cycles
    print('small: 4096 K4 cores, 10 two-link cores ok; min rho over K4 cores',float(mn))
def run_xcheck(N=60,seed=5):
    """glue random pieces to random exteriors, compare the functional with a from-scratch Tutte state sum and with brute-force orientations"""
    rnd=random.Random(seed);done=0
    ST=[''.join(L) for w in IRR for L in set(itertools.permutations(w))]
    while done<N:
        ns=rnd.randint(1,3);sub=[rnd.choice(ST) for _ in range(ns)];L=[rnd.choice((None,'P','S','R','T')) for _ in range(3)]
        links=[(i,3,t) for i,t in enumerate(L) if t]
        for q,((i,j),s) in enumerate(zip(PRS,sub)): links+=[(3,4+q,s[0]),(i,4+q,s[1]),(j,4+q,s[2])]
        x=UNIT4
        for i,t in enumerate(L):
            if t: x=conv(x,link4(t,i),J4)
        for pr,s in zip(PRS,sub): x=conv(x,embed(star(tuple(s))[0],(3,)+pr),J4)
        r=forget(x); assert r==vec(corenet(3,4+ns,links),P3)
        nF=rnd.randint(3,5);Fe=[(a,b) for a in range(nF) for b in range(a) for _ in range(rnd.choice((0,1,1,2)))]
        tot=[0,0,0]
        for a,p in enumerate(P3):
            c=list(range(nF))
            for i in range(3):
                for j in range(i):
                    if p[i]==p[j]: u,v=c[i],c[j];c=[u if y==v else y for y in c]
            q=canon(c);z=network(1,max(q)+1,[(q[u],q[v]) for u,v in Fe]).get((0,),(0,0,0))
            for i in range(3): tot[i]+=r[i][a]*z[i]
        cnt=[nF];mp={0:0,1:1,2:2}
        def new(): cnt[0]+=1;return cnt[0]-1
        for k in range(3,4+ns): mp[k]=new()
        G=list(Fe)
        for u,v,t in links: G+=expand(t,mp[u],mp[v],new)
        def comps():
            f=list(range(cnt[0]))
            def fd(x):
                while f[x]!=x:x=f[x]
                return x
            for a,b in G:f[fd(a)]=fd(b)
            return len({fd(x) for x in range(cnt[0])})
        if comps()!=1 or cnt[0]>10: continue
        # from-scratch full state sum on the expanded plain graph
        assert tuple(tot)==network(1,cnt[0],G)[(0,)]; done+=1
    # orientation brute force of the evaluation points
    for ed,n in (([(0,1),(0,1),(1,2),(0,2),(2,3),(0,3)],4),([(0,1),(1,2),(2,0),(2,3),(3,4),(4,2),(0,1)],5)):
        A,D,B=network(1,n,ed)[(0,)]; assert A==tutteA(n,ed) and D==tutteD(n,ed)
    print('xcheck: %d random piece+exterior gluings agree with from-scratch state sums; orientation brute force agrees'%done)
def run_controls():
    """negative controls: the checker must reject corrupted certificates and must reject the four irreducible stars"""
    with gzip.open(os.path.join(HERE,'pieces_stars.json.gz'),'rt') as fh: certs=json.load(fh)
    rej=tot=0
    for ks,c in certs.items():
        k=json.loads(ks);T=tuple(tuple(k[0][5*i:5*i+5]) for i in range(3))
        check_cert(T,k[1],k[2],c)
        for bad in ([[n,l,u,v,int(w*0.9)] for n,l,u,v,w in c],[[n,l,2*u,v,w] for n,l,u,v,w in c],[[n,l,u,v//2,w] for n,l,u,v,w in c]):
            tot+=1
            try: check_cert(T,k[1],k[2],bad)
            except AssertionError: rej+=1
        for w in IRR:
            q=star(tuple(w));tot+=1
            try: check_cert(q[0],(0,0,0),q[2],c)
            except AssertionError: rej+=1
    assert rej==tot; print('controls: %d/%d corrupted or misapplied certificates rejected'%(rej,tot))
if __name__=='__main__':
    c=sys.argv[1]
    if c=='links': run_links()
    elif c=='small': run_small()
    elif c=='pieces': run_pieces(int(sys.argv[2]),int(sys.argv[3]))
    elif c=='xcheck': run_xcheck()
    elif c=='controls': run_controls()
    else: sys.exit('unknown command')
    print('OK',c)
