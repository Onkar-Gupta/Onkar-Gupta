import sys;sys.path.insert(0,'..')
import cv2,numpy as np,mediapipe as mp,onnxruntime as ort,os,time
os.chdir('/home/claude/v2/work')
exec(open('probe.py').read().split("cap=cv2")[0])
os.chdir('/home/claude/v2/work/hero')
F=np.load('frames.npy')
P=np.round(np.arange(150)*3.2).astype(int).tolist()+[0]
out={'idx':[],'box':[],'score':[],'lm':[],'vis':[],'has':[],'mask':[]}
t=time.time()
for k,j in enumerate(P):
    f=F[j];res=lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(f,cv2.COLOR_BGR2RGB).copy()))
    b,sc=yolox(f)
    if res.pose_landmarks:
        l=res.pose_landmarks[0];a=np.array([[p.x,p.y] for p in l]);v=np.array([p.visibility for p in l]);m=res.segmentation_masks[0].numpy_view().squeeze();h=1
    else: a=np.zeros((33,2));v=np.zeros(33);m=np.zeros(f.shape[:2],np.float32);h=0
    out['idx'].append(j);out['box'].append(b);out['score'].append(sc);out['lm'].append(a);out['vis'].append(v);out['has'].append(h);out['mask'].append((m*255).astype(np.uint8))
    if k%10==0:print(k,j,h,round(float(sc),2),time.time()-t,flush=True)
np.savez_compressed('det.npz',**{k:np.array(v) for k,v in out.items()})
