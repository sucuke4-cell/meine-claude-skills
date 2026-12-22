import json,os,sys,urllib.request as U
from concurrent.futures import ThreadPoolExecutor as T
def j(u):
    return json.load(U.urlopen(U.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=30))
def dl(u,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    d=U.urlopen(U.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=120).read(); open(p,'wb').write(d)
def one(a):
    k,n,res=a
    try:
        f=j('https://api.polyhaven.com/files/'+n)
        if k=='m':
            r=res if res in f['blend'] else '1k'; b=f['blend'][r]['blend']; dl(b['url'],f'ph/{n}/{n}.blend')
            for p,v in b.get('include',{}).items(): dl(v['url'],f'ph/{n}/{p}')
        elif k=='t':
            for m,o in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')):
                if m in f: dl(f[m][res]['jpg']['url'],f'ph/{n}/{o}.jpg')
        else: dl(f['hdri'][res]['hdr']['url'],f'ph/{n}.hdr')
        return 'ok '+n
    except Exception as e: return f'FAIL {n} {e!r}'
if __name__=='__main__':
    L=[tuple(x.split(':')) for x in sys.argv[1:]]
    with T(8) as p:
        for r in p.map(one,L): print(r)
