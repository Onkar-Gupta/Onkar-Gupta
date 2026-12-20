import sys,os,numpy as np,cv2
from PIL import Image
mode,out,q=sys.argv[1],sys.argv[2],int(sys.argv[3])
fr=[Image.open(f'fr_{mode}/{i:03d}.png').convert('RGBA') for i in range(150)]
A=[np.asarray(f).astype(np.int16)[...,:3] for f in fr]
d=[np.abs(A[i]-A[(i+1)%150]).mean() for i in range(150)]
print('seam 149->0:',round(d[149],2),'consec mean',round(np.mean(d[:148]),2),'max',round(max(d[:148]),2),'at',int(np.argmax(d[:148])))
dur=[67 if i%3!=1 else 66 for i in range(150)]
fr[0].save(out,save_all=True,append_images=fr[1:],duration=dur,loop=0,lossless=False,quality=q,method=4,alpha_quality=90)
print(out,os.path.getsize(out)//1024,'KB')
