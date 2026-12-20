import sys
from PIL import Image
def sheet(names,out,k=3,W=700):
    rows=[]
    for n in names:
        im=Image.open(f'/home/claude/v2/assets/{n}.webp');N=getattr(im,'n_frames',1);R=[]
        d=0
        for j in range(N): im.seek(j);d+=im.info.get('duration',0)
        for i in range(k):
            im.seek(int(N*(i+.4)/k));f=im.convert('RGBA');b=Image.new('RGBA',f.size,(13,17,23,255));b.alpha_composite(f);R.append(b.convert('RGB').resize((W,int(W*f.height/f.width))))
        print(n,im.size,N,d/1000,'s');c=Image.new('RGB',(W*k+10*k,R[0].height+10))
        for i,x in enumerate(R):c.paste(x,(i*(W+10),0))
        rows.append(c)
    c=Image.new('RGB',(rows[0].width,sum(r.height for r in rows)));y=0
    for r in rows:c.paste(r,(0,y));y+=r.height
    c.save(out,quality=88)
if __name__=='__main__': sheet(sys.argv[3:],sys.argv[1],int(sys.argv[2]))
