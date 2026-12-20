import sys;sys.argv=['x','desktop','50','0']
import numpy as np,cv2
exec(open('build.py').read().split("if __name__=='__main__'")[0])
band=(Nb>0)
res=[]
for k in range(0,150,3):
    P=prep(k);m=P['m']>.5
    hid=(m&band).sum()/band.sum()
    # hidden columns of ONKAR / GUPTA individually
    res.append((k,round(hid,3)))
print(res)
