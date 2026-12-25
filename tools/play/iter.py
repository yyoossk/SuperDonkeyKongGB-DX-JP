import subprocess,sys,os,re,time
l,gx,gy=map(int,sys.argv[1:4]);k='run/%02d'%l;n0=os.path.getsize
def rp(f):
    r=subprocess.run(['./replay','new2x.gbc',str(l),f,'0','it%d'%l],capture_output=True,text=True)
    d=re.search(r'DIE (\d+)',r.stderr);ok='ゴール1 やられ0' in r.stdout
    return ok,int(d[1]) if d else n0(f),r.stdout.strip()
base=open(k+'.key','rb').read();ok,good,_=rp(k+'.key');t0=time.time();seed=100;back=60
pre=base[:max(0,good-back)]
while time.time()-t0<float(sys.argv[4]):
    open(k+'.pre','wb').write(pre);seed+=1
    if os.path.exists(k+'.k2'):os.remove(k+'.k2')
    e=dict(os.environ,PRE=k+'.pre',NOV='20')
    subprocess.run(['./play4','new2x.gbc','x',str(l),str(gx),str(gy),k+'.k2',str(seed),'45','1'],env=e,capture_output=True)
    if not os.path.exists(k+'.k2'):back+=100;pre=pre[:-100];print('back',len(pre),flush=True);continue
    ok,good,s=rp(k+'.k2');b=open(k+'.k2','rb').read();print(seed,len(pre),len(b),good,ok,flush=True)
    if ok:os.replace(k+'.k2',k+'.key');print(s);break
    if good-70>len(pre):pre=b[:good-70]
    elif seed%3==0:pre=pre[:-60]
