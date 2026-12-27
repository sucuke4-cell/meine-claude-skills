"""Kick-Kick-Slam in WORLD space: the figure walks 4.4 studs forward, the game camera follows it (travel) and shakes a little at the hits (measured from the floor grid)."""
import copy,numpy as np
from edgeall import cams,travel
TR=np.load('fit/Ktravel.npy'); T0=float(travel()[0]); SHK=cams()[0]; GRID=(0,-.58-T0)       # grid lines in the world where the figure starts at z=0
TRf=lambda x: float(np.interp(x,np.arange(len(TR)),TR))
def wq(q,i):
    """pose (R15 vector, 48) or (W,T) of the camera frame -> world"""
    if isinstance(q,tuple): return q[0],q[1]+np.array([0,0,TR[i]])
    q=q.copy(); q[2]+=TR[i]; return q
def wv(v,i,shake=None):
    """camera of frame i: follows the figure; shake = camera-axis shift (3,)"""
    w=copy.copy(v); w.C=v.C+[0,0,TR[i]]+(v.R.T@shake if shake is not None else 0); return w

def style(S):
    """floor, sky, sun and shadow colours measured in the original kick video"""
    from scene import suns
    S.fl=np.array([.205,.243,.318,.31,.38,.465,.2,.24,.27]); S.bg=np.array([.63,.77,.82,.63,.77,.82]); S.suns=suns([-.92,1.,-.62],.10); S.shc=np.array([.30,.44,.53,.5,.56]); return S
