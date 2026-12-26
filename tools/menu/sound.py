import sys,os;sys.path.insert(0,'/home/claude/work/sameboy-harness/python')
from gr import GR
os.environ['GBWATCHLOG']='/tmp/w.log'
R=sys.argv[1] if len(sys.argv)>1 else 'fix.gbc'
def run(name,st,act,pre=None):
    if os.path.exists('/tmp/w.log'):os.remove('/tmp/w.log')
    g=GR(R);g.load_state(st);g.wait(30)
    if pre:pre(g)
    g.cmd('watch c780 48');n=0
    for i in range(240):
        g.cmd('wmark f');act(g,i);g.wait(1)
    g.cmd('wflush');g.sync();f=0;t=0;bad=[]
    for l in open('/tmp/w.log'):
        if l[0]=='M':bad.append(0);continue
        if 'pc=41c9' in l:bad[-1]+=1
    print(name,'音の処理 %.2f回/画面'%(sum(bad)/8/len(bad)),'0回の画面',bad.count(0),'最大',max(bad)/8);g.close()
no=lambda g,i:None
def hold(k):return lambda g,i:g.down(k) if i==0 else None
def tap(k,n):return lambda g,i:(g.down(k) if i%n==0 else g.up(k) if i%n==n//3 else None)
run('地図','/tmp/mapx.st',no)
M='/tmp/menx.st'
run('メニュー待ち',M,no)
dn=lambda g:g.press('D',4,30)
run('メニュー 下おしっぱなし',M,hold('D'))
run('色 A連打',M,tap('A',12),dn);run('色 Aおしっぱなし',M,hold('A'),dn)
ls=lambda g:g.press('A',4,120)
run('リスト待ち',M,no,ls);run('リスト 右連打',M,tap('R',30),ls);run('リスト 右おしっぱなし',M,hold('R'),ls)
run('開くとき','/tmp/mapx.st',tap('s',400));run('リストを開くとき',M,tap('A',400))
