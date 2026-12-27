import sys; AA=sys.argv; import refit; from refit import *; sys.argv=AA
FR=[60,150,340,420,500,560,620,700,790,880,950,1020,1150,1220,1330,1410,1500,1560,1630,1690,1766,1830,2003,2125,2180,2300,2410,2520,2630,2870,2970,3040,3110,4560,4616,4640,4680,4740,4780,4860,4900,4950,5010,5250,5340,5456,5490,5580,5670]
def jb(a):
    k,i,img,u,q0=a; S=MV(k,ZZ[k]); S.at(img,i,u); r=solve(S,q0,0); return r[1],r[2]
def jc(a):
    k,i,img,q,U=a; S=MV(k,ZZ[k]); S.at(img,i,U[0]); return [S.ch(q,smallv(ZZ[k],k,i,u))[1] for u in U]
if __name__=='__main__':
    ZZ={k:loadz(k) for k in('R6','R15')}; J=[(k,i,im) for k in ZZ for i,im in frames(k,FR)]; Q=[ZZ[k]['Gw'][int(i-ZZ[k]['fr'][0])] for k,i,_ in J]; u={k:BASE.copy() for k in ZZ}
    for it in range(4):
        with mp.get_context('fork').Pool(4) as p:
            r=p.map(jb,[(k,i,im,u[k],q) for (k,i,im),q in zip(J,Q)],1); Q=[x[0] for x in r]; c=np.array([x[1] for x in r]); print(it,'main %.3f small %.3f (median)'%tuple(np.median(c,0)),'mean %.3f %.3f'%tuple(c.mean(0)),flush=True)
            st=np.array([1.5,.5,.25,.08])/(1+it*.7)
            for k in ZZ:
                x=u[k].copy()
                for sw in range(3):
                    D=[x]+[x+s*e for e in np.diag(st) for s in(-1,1)]; m=[(k_,i,im,q,D) for (k_,i,im),q in zip(J,Q) if k_==k]; o=np.array(p.map(jc,m,2)); s=np.minimum(o,2.5).mean(0); n=x.copy()
                    for j in range(4):
                        a,b,c_=s[1+2*j],s[0],s[2+2*j]; w=a-2*b+c_; n[j]+=np.clip(.5*(a-c_)/w if w>1e-6 else (np.sign(a-c_)*1.),-1,1)*st[j]
                    x=n
                u[k]=x; print('  ',k,x.round(3),'cost',s[0].round(3),flush=True)
    np.save('fit/smallcam.npy',np.array([u['R6'],u['R15']]))
