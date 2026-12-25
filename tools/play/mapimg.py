import sys;sys.path.insert(0,'sameboy-harness/python')
from gr import GR
from PIL import Image
l=int(sys.argv[1]);W_,H_=int(sys.argv[2]),int(sys.argv[3])
g=GR('new2x.gbc');g.load_state('run/new2x_%02d.st'%l);g.wait(2)
W=lambda a:(lambda v:v[0]+256*v[1])(g.peek(a,2))
im=Image.new('RGB',(W_+160,H_+160));x,y=W(0xc604),W(0xc607);print('start',x,y,'dim',W(0xc1a2));id0=g.peek(0xc29a);d=1;f=0;ck='/tmp/mi%d.st'%l
g.save_state(ck);cp=(x,y);sk=0
for yb in range(50,H_+60,95):
    while (x<W_-20 if d>0 else x>30):
        f+=1
        if abs(y-yb)>4:y+=3 if yb>y else -3
        else:x+=3*d
        g.cmd('kput %d %d'%(x,max(8,y)))
        if f%14==0:
            if g.peek(0xc29a)!=id0 or g.peek(0xc600)[0]==0x1e:
                g.load_state(ck);g.wait(1);sk+=1;x,y=cp;x+=d*(40+20*sk)
                if sk>25:break
                continue
            cx,cy=W(0xffa8),W(0xffab);g.shot('/tmp/mi%d.ppm'%l);im.paste(Image.open('/tmp/mi%d.ppm'%l).crop((0,0,160,126)),(cx,cy))
            if f%42==0 and abs(cx+80-x)<140:g.save_state(ck);cp=(x,y);sk=max(0,sk-1)
    d=-d
im.save('out/map_%02d.png'%l);print(im.size)
