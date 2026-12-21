import glob, os, sys, numpy as np, cv2
outs = sys.argv[1:]; n = len(outs)
fs = sorted(glob.glob('/tmp/claude-tool-results/*/*.png'), key=os.path.getmtime)
fs = [f for f in fs if (lambda s: s[0] >= 571 and s[1] >= 990)(cv2.imread(f).shape)][-3 * n:]
for k, o in enumerate(outs):
    A, B, C = [cv2.imread(f)[:571, :990] for f in fs[3 * k:3 * k + 3]]
    out = np.zeros((1188, 990, 3), np.uint8); out[0:571] = A; out[571:1142] = B; out[1142:1188] = C[525:571]
    m = np.zeros(out.shape[:2], np.uint8); m[571 + 305:571 + 345, 818:850] = 255   # mouse cursor at ~(828,325)
    out = cv2.inpaint(out, m, 6, cv2.INPAINT_TELEA)
    cv2.imwrite(o, out, [cv2.IMWRITE_JPEG_QUALITY, 92]); print(o)
