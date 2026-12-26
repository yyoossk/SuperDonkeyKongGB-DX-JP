# 追加メニューの音とボタンの直し（asm/menu.asm を組みこむ）。build.py から exec される
_sp.run([_t('rgbasm'),'-o','mn.o','asm/menu.asm'],check=True);_sp.run([_t('rgblink'),'-n','mn.sym','-o','mn.bin','mn.o'],check=True)
_s=open('mn.bin','rb').read();_S={n:int(a,16) for b,a,n in _r.findall(r'(\w+):(\w+) (\S+)',open('mn.sym').read())}
for _f in('mn.o','mn.bin','mn.sym'):_o.remove(_f)
_z=_S['MenuEnd'];assert _z<=0x5500 and not any(rom[B29+0x5320:B29+_z]);rom[B29+0x5320:B29+_z]=_s[B29+0x5320:B29+_z]
def _q(a,old,n,pad=0):
    old=bytes.fromhex(old);assert rom[B29+a:B29+a+len(old)]==old,(hex(a),rom[B29+a:B29+a+len(old)].hex());t=_S[n];rom[B29+a+1]=t&255;rom[B29+a+2]=t>>8
_q(0x4f10,'cdb04e','GetPad');_q(0x4fa7,'cdb04e','GetBtn');_q(0x4fe7,'cdb04e','GetBtn')
_q(0x5073,'cdcf4e','Frame');_q(0x5044,'c36050','MenuEnter')
# 使わなくなった処理を消す：押したあとの待ち時間（$428c）、ボタンの読み待ち（$4eb0）、リストの古い入力（$482e〜）
for _a in(0x4f31,0x4ff5,0x5f9b):
    assert rom[B29+_a+1:B29+_a+3]==b'\x8c\x42';rom[B29+_a:B29+_a+3]=bytes(3)
rom[B29+0x428c:B29+0x42a2]=bytes(0x16);rom[B29+0x4eb0:B29+0x4ecf]=bytes(0x1f)
rom[B29+0x482e:B29+0x4842]=bytes([0xc3,_S['ListLoop']&255,_S['ListLoop']>>8])+bytes(0x11);rom[B29+0x4846:B29+0x485a]=bytes(0x14)
assert rom[B29+0x4862:B29+0x4868]==bytes.fromhex('180ccb4f2015');rom[B29+0x4864:B29+0x4868]=bytes(4)
assert rom[B29+0x4ff5:B29+0x4ff8]==bytes(3);rom[B29+0x4ff5:B29+0x4ff8]=bytes([0xcd,_S['MenuExit']&255,_S['MenuExit']>>8])
assert rom[B29+0x501a:B29+0x501e]==bytes.fromhex('3e07e04b');rom[B29+0x501a:B29+0x501e]=bytes([0xcd,_S['MenuOpen']&255,_S['MenuOpen']>>8,0])
_q(0x5e13,'cdf45d','Step')
assert rom[B29+0x5e34:B29+0x5e3a]==bytes.fromhex('f041cb4f20fa');rom[B29+0x5e34:B29+0x5e3a]=bytes([0xcd,_S['StepE']&255,_S['StepE']>>8,0,0,0])
