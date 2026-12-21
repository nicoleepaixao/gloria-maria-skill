import sys
from PIL import Image
# crop2.py src regionW regionH cw ch cols outdir names...
src, rw, rh, cw, ch, cols, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
im = Image.open(src); W, H = im.size; sx = W / rw; sy = H / rh
for i, n in enumerate(sys.argv[8:]):
    if n == '-': continue
    r, c = divmod(i, cols); x = c * (cw + 4); y = r * (ch + 4)
    im.crop((int(x*sx)+1, int(y*sy)+1, int((x+cw)*sx)-1, int((y+ch)*sy)-1)).convert('RGB').save(f'{out}/{n}.jpg', quality=92)
    print(n, im.crop((0,0,1,1)).size, int(cw*sx), int(ch*sy))
