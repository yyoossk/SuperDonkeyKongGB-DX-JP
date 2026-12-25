# 落下と相棒の検査
import sys;sys.path.insert(0,'/home/claude/work/sameboy-harness/python')
from gr import GR
from PIL import Image
import os
rom=sys.argv[1];only=sys.argv[2:]
tag=rom[:3]
for l,pts in((19,[(300,60),(900,60),(150,60),(700,400)]),(22,[(300,60),(900,60),(600,300)]),(32,[(950,300),(150,300),(600,900)]),(3,[(600,20)]),(0,[(300,20)]),(24,[(600,20)]),(21,[(700,20)])):
    if only and str(l) not in only:continue
    for x,y in pts:
        g=GR(rom,model='cgb');g.load_state('run/new2x_%02d.st'%l);g.wait(5)
        W=lambda a:(lambda v:v[0]+256*v[1])(g.peek(a,2))
        cx,cy=W(0xc604),W(0xc607)
        while abs(cx-x)>3 or abs(cy-y)>3:
            cx+=max(-4,min(4,x-cx));cy+=max(-3,min(3,y-cy));g.cmd('kput %d %d'%(cx,cy))
        for i in range(20):g.cmd('kput %d %d'%(cx,cy))
        g.poke(0xc65d,1);v0=g.peek(0xc66d)[0];mx=0;res='なし';im=Image.new('RGB',(8*162,146));k=0
        for f in range(600):
            g.wait(1);yy=W(0xc607);d=yy-W(0xffab);s=g.peek(0xc600)[0]
            if f%12==0 and k<8 and f>20:
                g.shot('/tmp/tf%s.png'%tag);im.paste(Image.open('/tmp/tf%s.png'%tag).convert('RGB'),(k*162,0));k+=1
            if g.peek(0xc66d)[0]!=v0:res='残り数が減った';break
            mx=max(mx,d)
            if s==0x28 and f>5:res='着地';break
        im.save('out/tf_%s_%d_%d.png'%(tag,l,x))
        print(tag,l,(x,y),'最後y',yy,'画面からの最大',mx,res,'相棒',g.peek(0xc65d)[0],'f',f,flush=True);g.close()
