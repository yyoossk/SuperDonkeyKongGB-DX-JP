import sys;sys.path.insert(0,'sameboy-harness/python')
from gr import GR
import numpy as np
R=[]
for r in('old1x.gbc','new2x.gbc'):
    g=GR(r);g.wait(700);g.press('S',4,120);g.press('S',4,350);g.press('A',4,330);g.rec('/tmp/au_%s'%r[:3]);g.wait(900);g.stop();g.close()
    a=np.frombuffer(open('/tmp/au_%s.pcm'%r[:3],'rb').read(),np.int16).reshape(-1,2).astype(float).mean(1);R.append(a)
n=min(map(len,R));a,b=[x[:n]-x[:n].mean() for x in R];w=2400
S=[]
for x in(a,b):
    f=np.abs(np.fft.rfft(x[:n//w*w].reshape(-1,w)*np.hanning(w),axis=1))[:,:300];S.append(f)
best=max(((np.corrcoef(S[0][20:-20].ravel(),S[1][20+k:len(S[1])-20+k].ravel())[0,1]),k) for k in range(-15,16))
print('音のスペクトルの一致',best)
