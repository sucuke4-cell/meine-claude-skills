"""sfx_synth: the synthesizer parts our recordings lack (tones that fall, detuned saws, FM, struck metal, moving resonant filter, comb, frequency shift, drive in three bands, stereo tail). Mono arrays unless noted, 48 kHz.
Used by sfx_anime.py. Rules and numbers: skills/sfx-designer/references/anime-toene.md"""
import numpy as np
from numba import njit
from scipy.signal import butter, sosfilt, sosfiltfilt, hilbert, fftconvolve, resample_poly
R=48000; T=2*np.pi; db=lambda x:10**(x/20); N=lambda s:int(round(s*R)); G=lambda s=0:np.random.default_rng(s)
def cv(p,sec,exp=True):                       # curve through [[t,v],...]; exp=True: straight line in log = musical pitch/filter glide
    p=np.array(p,float); t=np.arange(N(sec))/R; return np.exp(np.interp(t,p[:,0],np.log(np.maximum(p[:,1],1e-5)))) if exp else np.interp(t,p[:,0],p[:,1])
def drop(f0,f1,tau,sec): return f1+(f0-f1)*np.exp(-np.arange(N(sec))/R/tau)        # pitch drop of a hit: fast first, then lands
def ad(sec,a,t60,hold=0): t=np.arange(N(sec))/R; return np.minimum(t/max(a,1/R),1)*np.where(t<a+hold,1,10**(-3*(t-a-hold)/t60))  # a s attack, then -60 dB in t60 s
def ph(f,sec=None): f=np.full(N(sec),float(f)) if np.isscalar(f) else f; return np.cumsum(f)/R
def sine(f,sec=None,p0=0): return np.sin(T*(ph(f,sec)+p0))
def saw(f,sec=None,p0=0):                      # band-limited (polyBLEP)
    f=np.full(N(sec),float(f)) if np.isscalar(f) else f; p=(np.cumsum(f)/R+p0)%1; d=f/R; y=2*p-1; a=p<d; b=p>1-d; q=p/d; y=y-np.where(a,2*q-q*q-1,0); q=(p-1)/d; return y-np.where(b,q*q+2*q+1,0)
def ssaw(f,sec=None,n=7,cents=18,seed=1): g=G(seed); return sum(saw((np.full(N(sec),float(f)) if np.isscalar(f) else f)*2**(c/1200),p0=g.random()) for c in np.linspace(-cents,cents,n))/n**.5
def fm(fc,ratio,idx,sec=None,fb=0): fc=np.full(N(sec),float(fc)) if np.isscalar(fc) else fc; return np.sin(T*np.cumsum(fc)/R+idx*np.sin(T*np.cumsum(fc*ratio)/R))
def white(sec,seed=1): return G(seed).standard_normal(N(sec))*.3
def pink(sec,seed=1): n=N(sec); X=np.fft.rfft(G(seed).standard_normal(n)); f=np.maximum(np.fft.rfftfreq(n,1/R),20); y=np.fft.irfft(X/np.sqrt(f),n); return y/y.std()*.3
def brown(sec,seed=1): n=N(sec); X=np.fft.rfft(G(seed).standard_normal(n)); f=np.maximum(np.fft.rfftfreq(n,1/R),25); y=np.fft.irfft(X/f,n); return y/y.std()*.3
@njit(cache=True)
def _svf(x,f,q,m):                            # zero-delay state-variable filter: cutoff and resonance may move every sample
    a=b=0.; y=np.empty_like(x)
    for i in range(len(x)):
        g=np.tan(np.pi*min(f[i],21000.)/48000.); k=1/q[i]; h=1/(1+g*(g+k)); v1=h*(a+g*(x[i]-b)); v2=b+g*v1; a=2*v1-a; b=2*v2-b
        y[i]=v2 if m==0 else (v1*k if m==1 else x[i]-k*v1-v2)
    return y
def svf(x,f,q=.7,m='lp'): z=lambda v:np.full(len(x),float(v)) if np.isscalar(v) else v[:len(x)].astype(float); return _svf(x.astype(float),z(f),z(q),{'lp':0,'bp':1,'hp':2}[m])
@njit(cache=True)
def _comb(x,d,fb,damp):
    n=len(x); y=np.zeros(n); z=0.
    for i in range(n):
        p=i-d[i]; v=0.
        if p>=1: k=int(p); v=y[k]*(1-(p-k))+y[k+1 if k+1<i else k]*(p-k)
        z=z*damp+v*(1-damp); y[i]=x[i]+fb*z
    return y
def comb(x,ms,fb=.8,damp=.2): return _comb(x,(np.full(len(x),float(ms)) if np.isscalar(ms) else ms)/1000*R,fb,damp)*(1-abs(fb))
def fshift(x,hz): return np.real(hilbert(x)*np.exp(1j*T*np.cumsum(np.full(len(x),float(hz)) if np.isscalar(hz) else hz)/R))   # adds Hz to every partial (not x factor): harmonic -> alien
def flt(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=R,output='sos'),x,axis=0)
def over(x,fn): return resample_poly(fn(resample_poly(x,4,1)),1,4)[:len(x)]      # 4x oversampled non-linearity
def nz(x): return x/(np.abs(x).max()+1e-9)
def sat(x,d,k='tanh',bias=0): return over(nz(x)*db(d),{'tanh':lambda v:np.tanh(v+bias)-np.tanh(bias),'hard':lambda v:np.clip(v,-1,1),'fold':lambda v:np.sin(np.pi/2*v)}[k])
def bands(x,fs=(180,2200)): lo=sosfiltfilt(butter(2,fs[0],'lp',fs=R,output='sos'),x); hi=sosfiltfilt(butter(2,fs[1],'hp',fs=R,output='sos'),x); return lo,x-lo-hi,hi
def mbsat(x,d=(6,12,9),g=(0,0,0)): return sum(sat(b,a)*np.abs(b).max()*db(-a*.35+c) for b,a,c in zip(bands(x),d,g))
def follow(x,a,r):
    return _fol(np.abs(x),np.exp(-1/(a*R)),np.exp(-1/(r*R)))
@njit(cache=True)
def _fol(x,a,r):
    y=np.empty_like(x); e=0.
    for i in range(len(x)): c=a if x[i]>e else r; e=c*e+(1-c)*x[i]; y[i]=e
    return y
def trans(x,att=6,sus=0): f=follow(x,.0005,.06); s=follow(x,.02,.06); r=np.clip(20*np.log10((f+1e-4)/(s+1e-4)),0,12)/12; return x*db(att*r+sus*(1-r))    # fast minus slow follower
def modal(sec,f,t60,g,seed=1,beat=.002):      # struck metal/glass: every partial its own decay, doubled for the shimmer of real metal
    t=np.arange(N(sec))/R; r=G(seed); y=0
    for a,b,c in zip(f,t60,g): y=y+c*10**(-3*t/b)*(np.sin(T*a*t+r.random()*.5)+.6*np.sin(T*a*(1+beat*r.uniform(.5,1.5))*t+r.random()*.5))
    return y
BAR=np.array([1,2.756,5.404,8.933,13.34]); 
def rev(x,sec=1.,pre=.012,lp=5000,hp=300,seed=3,mix=.25):    # stereo tail, highs die faster, low cut on the return
    n=N(sec); t=np.arange(n)/R; o=[]
    for c in (0,1): g=G(seed+c).standard_normal(n); lo=flt(g,min(lp,1500),'lp'); hi=flt(g,min(lp,1500),'hp'); o.append(np.r_[np.zeros(N(pre)),flt(flt(lo*10**(-3*t/sec)+hi*10**(-3*t/(sec*.5)),lp,'lp'),hp,'hp')])
    x=x if x.ndim==2 else np.stack([x,x],1); y=np.stack([fftconvolve(x[:,c],o[c]/np.sqrt((o[c]**2).sum())) for c in (0,1)],1); z=np.zeros_like(y); z[:len(x)]=x; return z+y*mix
def shim(x,sec=2,mix=.3): y=rev(x,sec,mix=1)[:,:]; up=np.stack([np.r_[resample_poly(y[:,c],1,2),np.zeros(len(y))][:len(y)] for c in (0,1)],1); return rev(x,sec,mix=mix)[:len(y)]+rev(up,sec,mix=1)[:len(y)]*mix*.5
def put(L,sec):                               # L: [at, gain dB, signal, pan]; every signal is set to peak 1 first, gain = balance of the layers
    o=np.zeros((N(sec),2))
    for at,g,x,*p in L:
        x=x if x.ndim==2 else np.stack([x,x],1); x=x/(np.abs(x).max()+1e-9)*db(g); p=p[0] if p else 0; i=N(at); x=x[:max(0,len(o)-i)]; o[i:i+len(x)]+=x*np.array([1-max(p,0),1+min(p,0)])
    return o
def master(y,clip=3,fade=.03,top=.84):        # rumble cut, soft clip (peaks lose `clip` dB), ceiling, edges
    y=sosfilt(butter(2,28,'hp',fs=R,output='sos'),y,axis=0); y=y/(np.abs(y).max()+1e-9)*db(clip); y=np.stack([over(y[:,c],np.tanh) for c in (0,1)],1); y=y/np.abs(y).max()*top; k=24; y[:k]*=np.linspace(0,1,k)[:,None]; f=min(N(fade),len(y)//3); y[-f:]*=np.linspace(1,0,f)[:,None]**2; return y
def st(x,ms=11,g=.35): d=N(ms/1000); s=np.r_[np.zeros(d),x][:len(x)]; s=flt(s,500,'hp'); return np.stack([x+g*s,x-g*s],1)     # width by a side signal only: the mono sum is exactly x
def grains(sec,times,fn,seed=5): 
    g=G(seed); o=np.zeros((N(sec)+N(.5),2))
    for t in times: q=fn(g); p=g.uniform(-.7,.7); i=N(t); q=q[:max(0,len(o)-i)]; o[i:i+len(q)]+=q[:,None]*np.array([1-max(p,0),1+min(p,0)])*g.uniform(.35,1)
    return o[:N(sec)]
def punch(f0=320,f1=80,tau=.03,t60=.35,d=14,sec=.5): return sat(sine(drop(f0,f1,tau,sec),p0=.25)*ad(sec,.0004,t60),d)
def click(f=2500,ms=4,seed=1): return flt(white(.03,seed),f,'hp')*ad(.03,.0001,ms/1000*3)
