import sys;sys.path.insert(0,'sameboy-harness/python')
from gr import GR
from PIL import Image
rom,part=sys.argv[1],int(sys.argv[2]);tag=rom.split('.')[0]
g=GR(rom,model='cgb' if 'dx' in rom else 'dmg')
done=[1,0,9,0xb,0xd,0xa,5,2,0x18,0x2b,3,0x10,4,7,0x1d,6,8,0x37,0x12,0x13,0x16,0x1f,0x17,0x1c,0x1a,0x20,0x11,0xf,0x15,0x19,0x14,0x1e,0x1b,0x39,0xe]
ids=[i for i in range(0x72) if i not in done][part::2]
a=0x26b9 if tag=='dx' else 0x26c2
g.load_state('/tmp/zm_%s.st'%tag);g.wait(3);g.press('A',4,330);g.save_state('/tmp/zl_%s%d.st'%(tag,part))
for i in ids:
    g.load_state('/tmp/zl_%s%d.st'%(tag,part));g.wait(2);g.poke(0xcaac,i+1);g.cmd('call %x'%a)
    for k in range(3):
        g.wait([200,120,200][k]);g.shot('/tmp/i_%s_%02x_%d.png'%(tag,i,k))
        if k==1:g.down('R')
    g.up('R')
g.close()
