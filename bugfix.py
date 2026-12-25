# もとのゲームにあったバグの修正（asm/bugfix.asm を組みこむ）。build.py から exec される
_sp.run([_t('rgbasm'),'-o','bf.o','asm/bugfix.asm'],check=True);_sp.run([_t('rgblink'),'-n','bf.sym','-o','bf.bin','bf.o'],check=True)
_s=open('bf.bin','rb').read();_S={n:int(b,16)*0x4000+(int(a,16)&0x3fff) if int(b,16) else int(a,16) for b,a,n in _r.findall(r'(\w+):(\w+) (\S+)',open('bf.sym').read())}
for _f in('bf.o','bf.bin','bf.sym'):_o.remove(_f)
for _a,_z,_m in((0x1d24,_S['SmallEnd'],0x1d3a),(0x44c,_S['DeepMainEnd'],0x47f),(0x427,_S['DeepTailEnd'],0x435),(0x3b20,_S['CamEnd'],0x3b59)):
    assert _z<=_m and not any(rom[_a:_z]),(hex(_a),hex(_z)); rom[_a:_z]=_s[_a:_z]
_z=_S['PartnerEnd'];assert _z<=0xcd2b and rom[0xcce3:0xcce7]==bytes.fromhex('f0a8c610')
rom[0xcce3:0xcd2b]=bytes(0x48);rom[0xcce3:_z]=_s[0xcce3:_z]
def _h(a,old,op,to):
    old=bytes.fromhex(old);assert rom[a:a+len(old)]==old,hex(a);to=(to&0x3fff)+0x4000 if to>=0x4000 else to
    rom[a:a+len(old)]=bytes([op,to&255,to>>8])+bytes(len(old)-3)
_h(0x341,'2176c3',0xcd,_S['Random'])
_h(0x10c9b,'c29223',0xc2,_S['NutAbove'])
_h(0x5f05,'f0abc6684ff0acce0047c9',0xc3,_S['CamFloor'])
_h(0xd618,'21abff0eb8380e',0xda,_S['FallCheck'])
_h(0xffb3,'ea01c6c9',0xc3,_S['DuckEnd'])
