#!/usr/bin/env python3
"""スーパードンキーコングGB フルカラー化：DKL New Colors Mode v1.01 を日本版の番地に合わせて移す"""
import sys,glob
from gbdis import dis,one
us=open('us.gb','rb').read();jp=open('jp.gb','rb').read();dx=open('dx.gbc','rb').read()
def load(b):
    try:return [int(x) for x in open('maps/map%d.txt'%b)]
    except FileNotFoundError:return list(range(0x4000))
M=[load(b) for b in range(32)]
rom=bytearray(jp)+bytearray(dx[0x80000:])
fixlog=[]
def m0(a): return M[0][a]
def reloc(buf,off,end,pc,bank,name):
    """bufの[off,end)を命令として読み、ROM番地を日本版へ直す"""
    for p,q,n,t,r in list(dis(bytes(buf),off,end,pc)):
        if not r or r[0] not in 'jcd' or n!=3: continue
        a=r[1]
        if a<0x100 or a>=0x8000 or (r[0]=='i' and a<0x100): continue
        if t in('ld ($2000),a','ld ($3000),a','ld ($4000),a','ld ($0000),a'): continue
        if a<0x4000: b=M[0][a]
        elif not bank or bank>=0x20: continue
        else:
            b=M[bank][a-0x4000]; b=b+0x4000 if b>=0 else b
        assert b>=0,(name,hex(q),t)
        if a!=b:
            buf[p+1]=b&255;buf[p+2]=b>>8;fixlog.append('%s %04x %s -> $%04x'%(name,q,t,b))
# --- 1. もとの領域の変更（命令の区切りにそろえた範囲）
def put(a,z):
    b=a>>14;base=b<<14
    s=M[b][a-base];d=s-(a-base)
    assert all(M[b][k-base]==k-base+d for k in range(a,z)),hex(a)
    code=bytearray(dx[a:z]);buf=bytearray(b'\0'*0)+code
    reloc(buf,0,len(buf),(a-base)+(0x4000 if b else 0),b,'%02x'%b)
    rom[base+s:base+s+len(buf)]=buf
for a,z in [(0x1de,0x1ea),(0x1f0,0x1fd),(0x301,0x320),(0x33f,0x341),(0x49d,0x4a0),(0x4a6,0x4b7),(0x90c,0x92f),
            (0x19e3-6,0x19e9),(0x1a1e,0x1a22),(0x1a62,0x1a65),(0x1c8f,0x1c96),(0x1d02,0x1d85),(0x28b7,0x28ba),
            (0x29e1,0x29e4),(0x3837,0x383d),(0x4172,0x4175),(0x41aa,0x41b7),(0x421a,0x421d),(0x445a,0x4471),
            (0xce00,0xce03),(0x33eaa,0x33eb7)]: put(a,z)
# ゴールの判定（日本版は1バイト短い）
g=0x390b; assert rom[g:g+10]==bytes.fromhex('fa7bc7b7c8fa2bcbb7c0'); rom[g:g+10]=bytes.fromhex('3e06e070cdfdda000000')
# 1バイトだけのデータ（曲の番号・タイル番号）
for a in range(0x80000):
    if us[a]!=dx[a] and a>0x4000 and a>>14 in(1,7,0xc):
        b=a>>14;c=M[b][a&0x3fff]
        if a>>14==1 and a!=0x6e1a: continue
        if b==0xc and a>=0x33ea0: continue
        c=(b<<14)+c; assert jp[c]==us[a],hex(a); rom[c]=dx[a]
# --- 2. 追加プログラム（バンク21=WRAM3/4/6へ写る、バンク29）
def code(b,a,z,base):
    o=b*0x4000+a-0x4000; reloc(rom,o,o+z-a,base,None if b==0x21 else b,'%02x'%b)
CODE21=[(0x4000,0x4032),(0x403c,0x40ac),(0x40fb,0x4100)]
for a,z in CODE21: code(0x21,a,z,a)
W3=[(0,0x9),(0xb,0x11a),(0x200,0x277),(0x280,0x3a3),(0x3d0,0x4f2),(0x500,0x5dc),(0x700,0x7e1),(0x7fa,0x8ca),(0x906,0xa31),
    (0xa50,0xab0),(0xab0,0xacd),(0xaf7,0xb00),(0xb00,0xbbf),(0xc00,0xc32),(0xd00,0xdb2),(0xef8,0xf1d),(0xf1e,0xfbf)]
for a,z in W3: code(0x21,0x5000+a,0x5000+z,0xd000+a)
W6=[(0xaf0,0xb58),(0xba0,0xc01),(0xc50,0xcc9),(0xd00,0xdb7),(0xf00,0xfd4)]
for a,z in W6: code(0x21,0x7000+a,0x7000+z,0xd000+a)
C29=[(0x4000,0x405d),(0x40e0,0x40ed),(0x4110,0x4111),(0x4112,0x4121),(0x4123,0x419d),(0x41f8,0x42aa),(0x4424,0x4500),(0x461b,0x46de),(0x482e,0x48b7),(0x4eb0,0x4f64),(0x4f98,0x5047),
     (0x5060,0x50f0),(0x5100,0x51e1),(0x5300,0x5312),(0x5df4,0x5f9f)]
for a,z in C29: code(0x29,a,z,a)
assert rom[0x85227:0x85229]==b'\x49\x60'; rom[0x85227:0x85229]=b'\x44\x60'   # つづきからの画面の配置データ
# --- 3. ヘッダー（題名は日本版のまま）
rom[0x143]=dx[0x143]; rom[0x146:0x14a]=dx[0x146:0x14a]
GBPAL=int(__import__('os').environ.get('GBPAL','1')); exec(open('jpfix.py').read()); exec(open('speed.py').read()); exec(open('bugfix.py').read()); exec(open('menu.py').read()); exec(open('color.py').read())
rom[0x14d]=(-sum(rom[0x134:0x14d])-25)&255
rom[0x14e]=rom[0x14f]=0; s=sum(rom)&0xffff; rom[0x14e]=s>>8;rom[0x14f]=s&255
open('jpdx.gbc','wb').write(rom)
if '-v' in sys.argv:
    print('\n'.join(fixlog)); print(rom[0x134:0x150].hex(),len(fixlog))
