# 全ステージの端から端まで飛びまわり、画面内の色の割り当て（タイル番号→色の表）と処理落ちを全部調べる
import sys,math,pickle,os;sys.path.insert(0,'sameboy-harness/python')
from gr import GR
from PIL import Image
rom=sys.argv[1];tag=rom.split('.')[0];lv=[int(x) for x in sys.argv[2].split(',')];step=int(sys.argv[3]) if len(sys.argv)>3 else 4
g=GR(rom);os.makedirs('fly',exist_ok=True)
g.wait(700);g.press('S',4,120);g.press('S',4,350);st='/tmp/fl2_%s_%d.st'%(tag,lv[0]);g.save_state(st)
for l in lv:
    w=0 if l<10 else 1 if l<18 else 2 if l<26 else 3
    def enter():
        g.load_state(st);g.wait(3);g.poke(0xc58d,w);g.poke(0xc58a,l-[0,10,18,26][w]);g.wait(2);g.press('A',4,330);g.save_state(st+'l')
    enter();id0=g.peek(0xc29a);tbl=g.wpeek(3,0xd600,256)
    bad=chk=lost=tot=dead=0;badpos=[];shots=0;pal0=g.pals()
    EX={0:4100,1:6800,3:4100,5:5300,6:7960,7:4900,8:5590,10:5900,11:5480,13:6410,16:5750,18:5530,20:4480,21:5630,23:6100,24:6070,26:4990,27:6080,28:4940,29:5750,30:6460,31:4570,2:4670,4:4570,14:4440,12:1640,15:1940,19:1340,22:1470,32:1340}[l]
    c=lambda:(lambda v:v[0]+256*v[1])(g.peek(0xc376,2));seen=set();maxsp=0
    HH=int(os.environ.get('HH','520'))
    for band in range(int(os.environ.get('B0','0')),int(os.environ.get('B1','4'))):
        x=int(os.environ.get('SX','24'));yb=60+band*115;f=0
        while x<EX and yb<HH:
            x+=step;f+=1;y=max(8,min(HH-20,yb+70*math.sin(f/21)))
            yv=int(y)
            g.poke(0xc604,x&255);g.poke(0xc605,x>>8);g.poke(0xc607,yv&255);g.poke(0xc608,yv>>8)
            if f%6==0:g.poke(0xc66d,5);g.poke(0xc77b,0)
            if f%8==1:a=c()
            if f%8==0:sxp=g.peek(0xffa8)[0]
            g.wait(1)
            if f%8==0:
                b=c();d=(b-a)&0xffff
                s=g.peek(0xc600)[0]
                if g.peek(0xc29a)!=id0 or s in(0x1e,) or d<3:
                    dead+=1;g.load_state(st+'l');g.wait(1);x+=24;continue
                if d<=8:tot+=8;lost+=8-d
                sx,sy=sxp,g.peek(0xff42)[0]
                
                if g.peek(0xc29a)!=id0:continue
                t=g.vpeek(0,0x9800,0x400);at=g.vpeek(1,0x9800,0x400);n=0;seen.add(((g.peek(0xffa9)[0]*256+g.peek(0xffa8)[0])>>7,(g.peek(0xffac)[0]*256+g.peek(0xffab)[0])>>6))
                for r in range(17):
                    for q in range(21):
                        if r*8-(sy&7)>=128 or q*8-(sx&7)>=160:continue
                        k=((sy>>3)+r&31)*32+((sx>>3)+q&31);chk+=1
                        if at[k]&0xf!=tbl[t[k]] and not(t[k]==0 and at[k]==0):n+=1
                if n:
                    L=[(q,r) for r in range(17) for q in range(21) if not(r*8-(sy&7)>=128 or q*8-(sx&7)>=160) and at[((sy>>3)+r&31)*32+((sx>>3)+q&31)]&15!=tbl[t[((sy>>3)+r&31)*32+((sx>>3)+q&31)]]]
                    bad+=n;badpos.append((x,int(y),n,L[:6]))
                    if shots<3 and n>3:g.shot('fly/%s_%02d_%d.png'%(tag,l,shots));shots+=1
    ys=[b for a,b in seen];xs=[a for a,b in seen]
    print('%s %2d 色ちがい %5d/%d (%d場面) 処理落ち %3d/%d やり直し %d 範囲 %d'%(tag,l,bad,chk,len(badpos),lost,tot,dead,len(seen)),(min(xs)*128,max(xs)*128,min(ys)*64,max(ys)*64),badpos[:3],flush=True)
g.close()
