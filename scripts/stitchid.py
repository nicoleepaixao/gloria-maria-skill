import glob,sys,numpy as np,cv2
o=sys.argv[1]; ids=sys.argv[2:5]
A,B,C=[cv2.imread(glob.glob(f'/tmp/claude-tool-results/*/*-{i}-*.png')[0])[:571,:990] for i in ids]
out=np.zeros((1188,990,3),np.uint8); out[0:571]=A; out[571:1142]=B; out[1142:1188]=C[525:571]
m=np.zeros(out.shape[:2],np.uint8); m[571+305:571+345,818:850]=255
cv2.imwrite(o,cv2.inpaint(out,m,6,cv2.INPAINT_TELEA),[cv2.IMWRITE_JPEG_QUALITY,92])
