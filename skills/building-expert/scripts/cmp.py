import sys, cv2, numpy as np
ref = cv2.imread('ref.png'); r = cv2.imread(sys.argv[1]); out = sys.argv[2]
r = cv2.resize(r, (ref.shape[1], ref.shape[0]))
blend = cv2.addWeighted(ref, 0.5, r, 0.5, 0)
# edge overlay: reference edges in magenta on render
e = cv2.Canny(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), 40, 90)
ov = r.copy(); ov[e > 0] = (255, 0, 255)
top = np.hstack([ref, r]); bot = np.hstack([blend, ov])
cv2.imwrite(out, np.vstack([top, bot]))
