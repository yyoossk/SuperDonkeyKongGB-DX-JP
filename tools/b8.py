import sys;sys.path.insert(0,'sameboy-harness/python')
from gr import GR
from PIL import Image
g=GR('jpdx.gbc');g.wait(2)
W=lambda a:(lambda v:v[0]+256*v[1])(g.peek(a,2))
def put(x,y):g.poke(0xc604,x&255);g.poke(0xc605,(x>>8)&255);g.poke(0xc607,y&255);g.poke(0xc608,(y>>8)&255)
def hit(n):
    g.load_state('/tmp/kstart.st');g.wait(1);t=0
    while not(g.peek(0xc1b0)[0]==0x3a and abs(W(0xc1b5)-W(0xc0b5))>50):put(W(0xc0b5),40);g.wait(1);t+=1
    g.poke(0xc0c2,n);x=W(0xc0b5);put(x,W(0xc0b8)-36)
    for i in range(14):
        g.wait(2);put(W(0xc0b5),W(0xc607))
        if g.peek(0xc0c2)[0]!=n:break
for n in range(1,14):
    hit(n);g.save_state('/tmp/hit%d.st'%n);r=[]
    for i in range(40):
        put(W(0xc0b5)-100,100);g.wait(3);r.append((g.peek(0xc0b0)[0],g.peek(0xc0b2)[0]))
    print(n,sorted(set(r)))
