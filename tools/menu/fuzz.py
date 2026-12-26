import sys,os,random;sys.path.insert(0,'/home/claude/work/sameboy-harness/python')
sd=int(sys.argv[1]);os.environ['GBWATCHLOG']=f'/tmp/fz{sd}.log'
from gr import GR
random.seed(sd);R='/home/claude/work/fix2.gbc';bad=0;n=0;low=0xffff;snd=0;fr=0
for t in range(6):
    g=GR(R);g.load_state('/tmp/mapx.st');g.wait(20);g.press('s',random.randint(2,20),40)
    g.cmd('watch c770 48');exp=None
    mode='m'
    for i in range(120):
        c0=g.wpeek(3,0xd548,1)[0];u0=g.wpeek(3,0xdff0,1)[0]
        k=random.choice('UDAAA');
        if mode=='l':k=random.choice('LRB')
        if mode=='m' and u0==0 and k=='A' and random.random()<.7:k='D'
        d=random.choice((2,2,3,4,5,12,40));w=random.randint(1,12)
        opened=mode=='m' and k=='A' and u0==0
        g.press(k,d,30 if opened or mode=='l' else w)
        c1=g.wpeek(3,0xd548,1)[0];u1=g.wpeek(3,0xdff0,1)[0]
        ec=(c0+1)%8 if mode=='m' and k=='A' and u0==1 else c0
        eu=1-u0 if mode=='m' and k in'UD' else u0
        n+=1
        if (c1,u1)!=(ec,eu):bad+=1;print('ちがい',sd,t,i,mode,k,d,w,(c0,u0),(c1,u1))
        if opened:mode='l'
        elif mode=='l' and k=='B':mode='m'
    if mode=='l':g.press('B',5,40)
    g.press('B',random.choice((3,30,80)),60)
    pc=g.pc();
    if 'bank=101' not in pc or g.peek(0xff4a)[0]<0x80:bad+=1;print('もどれない',t,pc,g.peek(0xff4a))
    g.cmd('wflush');g.sync();g.close()
    for l in open(f'/tmp/fz{sd}.log'):
        try:a=int(l.split()[0],16)
        except Exception:continue
        if 'bank=29' in l.replace('=129','=29') or 'bank=0c' in l or 'bank=10c' in l:low=min(low,a)
print('種',sd,'操作',n,'ちがい',bad,'スタック最深',hex(low))
