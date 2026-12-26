import sys,os;sys.path.insert(0,'/home/claude/work/sameboy-harness/python')
R=sys.argv[1];L='/tmp/st_%s.log'%R;os.environ['GBWATCHLOG']=L
from gr import GR
g=GR(R);g.load_state('/tmp/mapx.st');g.wait(20);g.cmd('watch c760 64')
g.press('s',6,60)
for i in range(6):
    g.press('A',4,60)
    for k in 'RRRRL':g.press(k,4,30+i)
    g.press('B',4,60);g.press('D',4,10);g.press('A',4,20+i);g.press('U',4,10)
g.press('B',6,100);g.cmd('wflush');g.sync();g.close()
d={}
for l in open(L):
    p=l.split()
    if len(p)==4:d.setdefault(int(p[0],16),{}).setdefault(p[2]+p[3],0);d[int(p[0],16)][p[2]+p[3]]+=1
for a in sorted(d):
    if a<0xc792:print(R,hex(a),sorted(d[a])[:5],len(d[a]))
