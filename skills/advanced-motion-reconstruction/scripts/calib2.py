from track import *; from concurrent.futures import ProcessPoolExecutor
A={int(r[0]):r[1:-1] for f in('fit/a.npy','fit/b.npy') for r in np.load(f)}; FR=[0,5,10,235]; IM={i:load(i) for i in FR}
V0=kick_views(); C0=[v.C.copy() for v in V0]
def ev(p):
    s,tx,tz=p; vs=kick_views(); vs[0].C=C0[0]*s; vs[1].C=C0[1]*s+np.array([tx,0,tz]); c=0
    for i in FR:
        q=A[i].copy(); q[:3]*=s; c+=fitframe([q],IM[i],levels=((.25,1.5,4),(.5,1.,3)),views=vs)[1]
    return c
if __name__=='__main__':
    p=np.array([1.,0,0]); st=np.array([.02,.12,.12]); t=time.time()
    with ProcessPoolExecutor(4) as ex:
        for it in range(3):
            P=[p]+[p+d*e for e in np.diag(st) for d in(-1,1)]; r=np.array(list(ex.map(ev,P))); g=[]
            for i in range(3):
                a,b,c=r[1+2*i],r[0],r[2+2*i]; den=a+c-2*b; g.append(np.clip(.5*(a-c)/den if den>0 else np.sign(a-c),-1.5,1.5))
            p=p+np.array(g)*st; print(it,r.round(1),p.round(4),round(time.time()-t),flush=True); st/=1.7
        print('final',ev(p))
    c=json.load(open('cams.json')); c['v1']['C']=(C0[0]*p[0]).tolist(); c['v2']['C']=(C0[1]*p[0]+np.array([p[1],0,p[2]])).tolist(); json.dump(c,open('cams2.json','w'))
