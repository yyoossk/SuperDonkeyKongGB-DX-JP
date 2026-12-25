import sys
rom=sys.argv[1];tag=rom.split('.')[0]
s=open('b8.py').read();s=s[:s.index('for n in range')].replace("'jpdx.gbc'","rom").replace('/tmp/kstart.st','/tmp/ks_%s.st'%tag)
s=s.replace("g=GR(rom)","g=GR(rom,model='cgb' if 'gbc' in rom else 'dmg')")
exec(s)
g.wait(700);g.press('S',4,120);g.press('S',4,350);g.poke(0xc58d,3);g.poke(0xc58a,7);g.wait(2);g.press('A',4,40)
for i in range(60):
    g.wait(3)
    if g.peek(0xc0b0)[0]==0x3b and g.peek(0xc600)[0]==0x28:break
g.save_state('/tmp/ks_%s.st'%tag)
hit.__globals__['pre']=None
# ca=1 にしてから踏む
_p=g.poke
def poke(a,v):
    if a==0xc0c2:_p(0xc0ca,1)
    _p(a,v)
g.poke=poke
_n=int(sys.argv[3]) if len(sys.argv)>3 else 60
hit(6);_p(0xc588,0x7f);[_p(a,255) for a in range(0xc582,0xc588)];print('hp',g.peek(0xc0b0,0x20));L=[]
g.save_state('/tmp/dead_%s.st'%tag)
def shot():
    f='/tmp/e_%s%03d.png'%(tag,len(L));g.shot(f);L.append(f)
import hashlib;last=None;info=[]
for i in range(int(sys.argv[2])):
    g.wait(_n);f='/tmp/e_%s%03d.png'%(tag,len(L));g.shot(f);h=hashlib.md5(Image.open(f).tobytes()).hexdigest()
    if h!=last:L.append(f);info.append((i,g.peek(0xc29a)[0]))
    last=h
print(info[:40]);print(g.pc())
open('/tmp/e_%s.n'%tag,'w').write(str(len(L)));L=L[::max(1,len(L)//72)]
im=Image.new('RGB',(12*162,((len(L)+11)//12)*146))
for i,x in enumerate(L):im.paste(Image.open(x).convert('RGB'),(i%12*162,i//12*146))
im.save('out/ending_%s.png'%tag)
