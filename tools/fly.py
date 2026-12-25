# 全ステージの端から端まで飛びまわり、画面内の色の割り当て（タイル番号→色の表）と処理落ちを全部調べる
import sys,math,pickle,os;sys.path.insert(0,'sameboy-harness/python')
from gr import GR
from PIL import Image
rom=sys.argv[1];tag=rom.split('.')[0];lv=[int(x) for x in sys.argv[2].split(',')];step=int(sys.argv[3]) if len(sys.argv)>3 else 4
g=GR(rom);os.makedirs('fly',exist_ok=True)
g.wait(700);g.press('S',4,120);g.press('S',4,350);st='/tmp/fl_%s_%d.st'%(tag,lv[0]);g.save_state(st)
for l in lv:
    w=0 if l<10 else 1 if l<18 else 2 if l<26 else 3
    def enter():
        g.load_state(st);g.wait(3);g.poke(0xc58d,w);g.poke(0xc58a,l-[0,10,18,26][w]);g.wait(2);g.press('A',4,330);g.save_state(st+'l')
    enter();id0=g.peek(0xc29a);tbl=g.wpeek(3,0xd600,256)
    bad=chk=lost=tot=dead=0;badpos=[];shots=0;pal0=g.pals()
    c=lambda:(lambda v:v[0]+256*v[1])(g.peek(0xc376,2));seen=set();maxsp=0
    for band in range(4):
        x=24;yb=60+band*115;f=0
        while x<4090:
            x+=step;f+=1;y=max(8,min(1015,yb+70*math.sin(f/21)))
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
