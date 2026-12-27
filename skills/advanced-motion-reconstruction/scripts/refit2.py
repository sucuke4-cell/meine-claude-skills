"""second, thorough solve of the whole take (both measured cameras, colours + white writing). python refit2.py KIND a b out.npz [start.npz]
key frames every 6: basin hopping until good; in between: from both neighbours; frames that stay worse than their surroundings get a longer search"""
import sys; AA=sys.argv; import hop as H; from hop import *; sys.argv=AA; import time
GOOD={'R6':1.3,'R15':1.15}
BANK={}   # movement name -> [(frame, pose)] of well solved frames; the best fitting ones are extra starts
def load_bank(K,files,per=90):
    lab=lambda f:next(((n if n!='Turn' else 'Idle') for a,b,n,k in TL[K] if a<=f<=b),'')
    A={}
    for f in files:
        r=np.load(f); s=r['c'].sum(1)
        for i,q,c in zip(r['fr'],r['Q'],s): A.setdefault(lab(int(i)),[]).append((int(i),q,c))
    for n,L in A.items(): c=np.array([x[2] for x in L]); L=[x for x in L if x[2]<=np.median(c)*1.15]; st=max(1,len(L)//per); BANK[n]=L[::st]
    print('bank',{n:len(L) for n,L in BANK.items()},flush=True)
def from_bank(S,k,i,n=2):
    nm=next(((m if m!='Turn' else 'Idle') for a,b,m,_ in TL[k] if a<=i<=b),''); L=BANK.get(nm,[]); o=[]
    for f,q,_ in L:
        if f==i: continue
        q=conv(Z,q,f,i); o.append((sum(S.ch(q)),f,q))
    o.sort(key=lambda t:t[0]); r=[]
    for c,f,q in o:
        if all(abs(f-g)>2 for g,_ in r): r.append((f,q))
        if len(r)==n: break
    return [q for _,q in r]
def one(S,i,starts,nmax,good,seed=0,quick=4):
    rng=np.random.default_rng(seed+i); _,M,_p=frm(Z,i); P=[]
    def add(q):
        q,_=S.fit([q],levels=LV); c=S.ch(q); P.append((sum(c),q,c)); P.sort(key=lambda t:t[0]); del P[4:]
    if len(starts)>2: starts=sorted(starts,key=lambda q:sum(S.ch(q)))[:2]
    for q in starts: add(q)
    t=0; last=0
    while t<nmax and (P[0][0]>good) and (t<quick or t-last<8):
        b=P[0][0]
        if t%10==5 and t<30: add(S.limbs(P[0][1],50,seed+t))
        else: add(pert(S,P[0 if t%3 else min(len(P)-1,t//3%4)][1],rng,M,1. if t<nmax*.5 else .5))
        if P[0][0]<b*.985: last=t
        t+=1
    return P[0]
def chunk(a):
    k,L=a; S=MV(k,Z); I=[i for i,_ in L]; im=dict(L); B={}; c0={}; g=GOOD[k]
    def do(i,extra,n,good,sd=0,bank=False):
        S.at(im[i],i,RA.u_(k,i)); st=[]
        if i in B: st.append(B[i][1])
        else: st.append(D0[i]); c0[i]=S.ch(D0[i])
        st+=[conv(Z,B[j][1],j,i) for j in extra]
        if not extra and i not in B: _,M,_p=frm(Z,i); q=D0[i].copy(); q[:3]+=M@np.array([0,0,-.8]); st.append(q)
        if bank and BANK: st+=from_bank(S,k,i)
        r=one(S,i,st,n,good,sd)
        if i not in B or r[0]<B[i][0]: B[i]=r
    keys=I[2::6]
    for i in keys: do(i,[],0,0)
    g=float(np.clip(1.07*np.median([B[i][0] for i in keys]),g,1.38 if k=='R15' else 1.5))   # what is good here: like the other key frames, but never worse than the cap (then the search goes on)
    for j,i in enumerate(keys): do(i,[keys[j-1]] if j else [],18,g,0,True)
    for j in range(len(keys)-2,-1,-1): do(keys[j],[keys[j+1]],0,0)
    m=np.median([B[i][0] for i in keys])
    for i in keys:
        if B[i][0]>max(g,1.15*m): nb=[x for x in keys if x!=i and abs(x-i)<=12]; do(i,nb,18,max(g,m),50)
    for i in sorted([x for x in I if x not in B],key=lambda x:min(abs(x-y) for y in keys)):
        nb=sorted(B,key=lambda x:abs(x-i)); lo=[x for x in nb if x<i][:1]; hi=[x for x in nb if x>i][:1]; do(i,lo+hi,0,0)
    for i in I:
        nb=[x for x in I if 0<abs(x-i)<=3]; m=np.median([B[x][0] for x in nb]); 
        if B[i][0]>max(.9,1.12*m): do(i,nb,8,max(g*.9,1.05*m),90,True)
    return [(i,B[i][1],B[i][2],c0.get(i,(np.nan,np.nan))) for i in I]
if __name__=='__main__':
    K,a,b,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; Z=loadz(K); H.ZZ={K:Z}; b=min(b,int(Z['fr'][-1])); f0=int(Z['fr'][0]); D0={i:Z['Gw'][i-f0] for i in range(a,b+1)}; t=time.time(); D={}
    for f in sys.argv[5:]:
        if f.startswith('bank='): load_bank(K,f[5:].split(','))
        else: r=np.load(f); D0.update({int(i):q for i,q in zip(r['fr'],r['Q'])})
    if os.path.exists(out): r=np.load(out); D={int(i):(q,c,c0) for i,q,c,c0 in zip(r['fr'],r['Q'],r['c'],r['c0'])}; print('continue with',len(D))
    def gen():
        L=[]
        for i,im in frames(K,range(a,b+1)):
            L.append((i,im))
            if len(L)==24 or i==b:
                if not all(x[0] in D for x in L): yield K,L
                L=[]
    def save(): f=sorted(D); np.savez(out,fr=np.array(f),Q=np.array([D[i][0] for i in f]),c=np.array([D[i][1] for i in f]),c0=np.array([D[i][2] for i in f]))
    with mp.get_context('fork').Pool(4) as p:
        for n,o in enumerate(p.imap(chunk,gen(),1)):
            for i,q,c,c0 in o: D[i]=(q,c,c0)
            x=np.array([c for _,_,c,_ in o]).mean(0); y=np.array([c for _,_,_,c in o]).mean(0); print(K,o[0][0],'old %.2f+%.2f new %.2f+%.2f max %.2f'%(*y,*x,max(sum(c) for _,_,c,_ in o)),round((time.time()-t)/60,1),'min',flush=True)
            if n%4==3: save()
    save(); print('done')
