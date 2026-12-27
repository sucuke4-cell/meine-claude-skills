"""R6 half | R15 half -> one frame. python joinhalves.py left_dir right_dir out_dir a b"""
import cv2,sys,os,numpy as np,multiprocessing as mp
l,r,o,a,b=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]); os.makedirs(o,exist_ok=True)
def one(i): cv2.imwrite(f'{o}/{i:05d}.jpg',np.hstack([cv2.imread(f'{d}/{i:05d}.jpg') for d in(l,r)]),[1,96])
if __name__=='__main__':
    with mp.Pool(4) as p: p.map(one,range(a,b+1),chunksize=16)
    print('joined',b-a+1)
