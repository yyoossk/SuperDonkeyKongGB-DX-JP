# 面の大きさを読み、左右に往復しながら上から下まで全部まわる。色の割り当て・処理落ちを検査し、ゴールを見つけたら触れてクリアまで確かめる
import sys,math;sys.path.insert(0,'sameboy-harness/python')
from gr import GR
rom=sys.argv[1];tag=rom.split('.')[0];lv=[int(x) for x in sys.argv[2].split(',')]
g=GR(rom);W=lambda a:(lambda v:v[0]+256*v[1])(g.peek(a,2))
def put(x,y):g.poke(0xc604,x&255);g.poke(0xc605,(x>>8)&255);g.poke(0xc607,y&255);g.poke(0xc608,(y>>8)&255)
g.wait(700);g.press('S',4,120);g.press('S',4,350);st='/tmp/sw_%s_%d.st'%(tag,lv[0]);g.save_state(st)
for l in lv:
    w=0 if l<10 else 1 if l<18 else 2 if l<26 else 3
    g.load_state(st);g.wait(3);g.poke(0xc58d,w);g.poke(0xc58a,l-[0,10,18,26][w]);g.wait(2);g.press('A',4,330)
    id0=g.peek(0xc29a);tbl=g.wpeek(3,0xd600,256);X=16000;pal0=g.pals()[3:131];H=W(0xc1a2)+96;x,y=W(0xc604),W(0xc607)
    ck=st+'c';g.save_state(ck);ckp=(x,y);bad=chk=0;lost=tot=dead=0;goal={};seen=set();pos=[];f=0;lcx=0;wide=1;why=[];mxx=0;c=lambda:W(0xc376);a=None
    bands=list(range(40,H,100))+[H-4]
    # いまいる高さから始めて、下→上の順に全部
    bands.sort(key=lambda b:abs(b-y) if '-n' in sys.argv else b);dr=1
    for yb in bands:
        tx=(X if mxx==0 or wide else mxx+130) if dr>0 else 24;skip=0;edge=0
        while (x<tx if dr>0 else x>tx):
            f+=1
            if abs(y-yb)>4:y+=3 if yb>y else -3
            else:x+=3*dr;y=yb+int(3*math.sin(f/9))
            if f%8==0:sxp=g.peek(0xffa8)[0]
            g.cmd('kput %d %d'%(x,max(8,y)))
            if f%8==0:
                b=c();s=g.peek(0xc600)[0];d=(b-a)&0xffff if a is not None else 8;a=b
                if g.peek(0xc29a)!=id0 or s==0x1e or d<3 or g.pals()[3:131]!=pal0:
                    dead+=1;why.append((x,y,hex(s),d,g.peek(0xc29a)[0]));g.load_state(ck);g.wait(1);skip+=1;x,y=ckp;x+=dr*(24+16*skip);x=max(24,min(X,x));a=None
                    if skip>40:break
                    continue
                if d<=8:tot+=8;lost+=8-d
                sx,sy=sxp,g.peek(0xff42)[0];t=g.vpeek(0,0x9800,0x400);at=g.vpeek(1,0x9800,0x400);n=0
                cx,cy=W(0xffa8),W(0xffab)
                edge=edge+1 if abs(cx+80-x)>110 and cx==lcx else 0;lcx=cx;seen.add((cx>>6,cy>>6))
                for r in range(17):
                    for q in range(21):
                        if r*8-(sy&7)>=128 or q*8-(sx&7)>=160:continue
                        k=((sy>>3)+r&31)*32+((sx>>3)+q&31);chk+=1
                        if at[k]&15!=tbl[t[k]] and not(t[k]==0 and at[k]==0):n+=1
                mxx=max(mxx,cx)
                if n:bad+=n;pos.append((cx,cy,n))
                if edge>10:
                    x=max(24,min(X,cx+80));break
                if not goal:
                    for k in range(8):
                        o=g.peek(0xc0b0+k*256,10)
                        if o[0] ==0x2b:goal[0]=(o[5]+o[6]*256,o[8]+o[9]*256,hex(o[0]));g.save_state(st+'g');break
                if f%40==0:
                    if abs(cx+80-x)<140:g.save_state(ck);ckp=(x,y);skip=max(0,skip-1)
        dr=-dr;wide=0 if edge>10 else wide
    res='ゴールなし'
    if goal:
        gx,gy,_=goal[0];res='ゴール%s×'%(goal[0],)
        for dy in (0,8,16,-8,24):
            g.load_state(st+'g');g.wait(1);ok=False
            for t in range(40):
                put(gx,gy+dy);g.poke(0xc66d,5);g.wait(2)
                if g.peek(0xc600)[0]==0x1e:ok=True;break
            if ok:break
        if ok:
            g.wait(60);g.shot('/tmp/sg_%s_%02d_0.png'%(tag,l))
            for t in range(16):
                g.wait(60)
                if g.peek(0xc58a)[0]!=l-[0,10,18,26][w] or (g.peek(0xc29a)!=id0):break
            g.wait(200);g.shot('/tmp/sg_%s_%02d_1.png'%(tag,l));res='ゴール%s クリア→%s'%(goal[0],g.peek(0xc58a)[0])
    print('%s %2d 広さ%dx%d 検査 %d画面 色ちがい %d/%d 処理落ち %d/%d まわった区画 %d/%d %s'%(tag,l,mxx+160,H+32,f,bad,chk,lost,tot,len(seen),(mxx//64+1)*((H-96)//64+1),res),pos[:3],'中断',why[:2],len(why),flush=True)
