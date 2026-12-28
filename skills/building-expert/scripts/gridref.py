import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]); x0,y0,x1,y1 = map(int, sys.argv[2:6]); s = int(sys.argv[6]); out = sys.argv[7]
c = cv2.resize(im[y0:y1, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST)
step = 10
for x in range((x0//step+1)*step, x1, step):
    col = (0,255,255) if x%50==0 else (0,120,120)
    cv2.line(c, ((x-x0)*s,0), ((x-x0)*s,c.shape[0]), col, 1)
    if x%50==0: cv2.putText(c, str(x), ((x-x0)*s+2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0,255,255), 1)
for y in range((y0//step+1)*step, y1, step):
    col = (255,0,255) if y%50==0 else (120,0,120)
    cv2.line(c, (0,(y-y0)*s), (c.shape[1],(y-y0)*s), col, 1)
    if y%50==0: cv2.putText(c, str(y), (2,(y-y0)*s-2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255,0,255), 1)
cv2.imwrite(out, c)
