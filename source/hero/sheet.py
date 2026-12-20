import sys,cv2,numpy as np
from PIL import Image
mode=sys.argv[1];ids=[int(a) for a in sys.argv[2].split(',')];cols=int(sys.argv[3]);sc=float(sys.argv[4])
ims=[]
for i in ids:
    im=np.asarray(Image.open(f'fr_{mode}/{i:03d}.png').convert('RGBA')).astype(np.float32)
    bg=np.array([60,60,60],np.float32);a=im[...,3:]/255;im=im[...,:3]*a+bg*(1-a)
    ims.append(cv2.resize(im.astype(np.uint8),None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA))
while len(ims)%cols:ims.append(np.zeros_like(ims[0]))
rows=[np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]
Image.fromarray(np.vstack(rows)).save(sys.argv[5])
