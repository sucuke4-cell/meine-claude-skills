"""the small camera of the original: it always looks at one point above the feet from one distance; two shot presets (open ground 155 deg / 4.85 high, tunnel 180 deg / 4.37 high), measured in smallpath.py + smallfit2.py"""
import os,numpy as np; from scipy.spatial.transform import Rotation as R
SFIX={k:np.load(f'fit/smallfix_{k}.npy') for k in('R6','R15') if os.path.exists(f'fit/smallfix_{k}.npy')}
def small(k,y):
    """y total yaw in degrees -> rotation (columns right, up, back), camera position over the floor in the root frame, f"""
    yA,hA,yB,hB,ty,D,fo=SFIX[k]; t=np.clip((y-155.4)/24.7,0,1); y=y+(180.05-yA-24.65)*t+(yA-155.4)*(1-t)*(y>150); h=hA+(hB-hA)*t; a=np.radians(y); r=np.sqrt(D*D-(h-ty)**2)
    return (R.from_euler('y',a)*R.from_euler('x',-np.arctan2(h-ty,r))).as_matrix(),np.array([r*np.sin(a),h,r*np.cos(a)]),fo
