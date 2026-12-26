# 雪山などで見えにくいノーティーと岩の色（asm/color.asm を組みこむ）。build.py から exec される
_sp.run([_t('rgbasm'),'-o','co.o','asm/color.asm'],check=True);_sp.run([_t('rgblink'),'-n','co.sym','-o','co.bin','co.o'],check=True)
_s=open('co.bin','rb').read();_S={n:int(a,16) for b,a,n in _r.findall(r'(\w+):(\w+) (\S+)',open('co.sym').read())}
for _f in('co.o','co.bin','co.sym'):_o.remove(_f)
_e=_S['ColorEnd']-0x7000;assert _S['StageColor']==0xdf20 and _e<=0x6fa0 and not any(rom[B21+0x6f1e:B21+0x6fa0]);rom[B21+0x6f20:B21+_e]=_s[B21+0x6f20:B21+_e]
assert rom[B21+0x6f00:B21+0x6f05]==bytes.fromhex('06102180c7');rom[B21+0x6f00:B21+0x6f05]=bytes.fromhex('cd20df0000')
