import sys, cv2, numpy as np
ref = cv2.imread('ref.png'); r = cv2.imread(sys.argv[1]); r = cv2.resize(r, (ref.shape[1], ref.shape[0]))
x0, y0, x1, y1, s = map(int, sys.argv[2:7])
e = cv2.Canny(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), 40, 90)
ov = (r * 0.75).astype(np.uint8); ov[e > 0] = (255, 0, 255)
a = cv2.resize(ov[y0:y1, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST)
b = cv2.resize(ref[y0:y1, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST)
cv2.imwrite(sys.argv[7], np.vstack([a, b]) if (x1-x0) > (y1-y0) else np.hstack([a, b]))
