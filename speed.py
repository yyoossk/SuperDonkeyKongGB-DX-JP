# いつも倍速モードで動かす（処理落ちと、スクロール中の色の書きこみ失敗をなくす）。build.py から exec される
import subprocess as _sp,re as _r,os as _o,shutil as _sh
_R=_o.environ.get('RGBDS','sameboy-harness/deps/rgbds'); _t=lambda n:_o.path.join(_R,n) if _o.path.exists(_o.path.join(_R,n)) else n
_sp.run([_t('rgbasm'),'-o','sync.o','asm/sync.asm'],check=True);_sp.run([_t('rgblink'),'-n','sync.sym','-o','sync.bin','sync.o'],check=True)
_s=open('sync.bin','rb').read();_e=int(_r.search(r'01:(\w+) SpEnd',open('sync.sym').read())[1],16);assert _e<=0x4900
for _f in('sync.o','sync.bin','sync.sym'):_o.remove(_f)
rom[0x36d:0x435]=_s[0x36d:0x435];rom[0x449:0x47f]=_s[0x449:0x47f]
assert rom[0x48d:0x492]==bytes([6,4,5,0x20,0xfd]);rom[0x48e]=0x26     # 143行目の表示が終わるまで待つ時間（倍速用）
assert rom[B21+0x4826:B21+0x482b]==bytes([0x3e,0,0xea,0xff,0xaf])
rom[B21+0x4826:B21+0x482c]=bytes([0xc9,0,0,0,0,0])                    # 使わなくなった設定の保存をやめる
rom[B21+0x482c:B21+0x483c]=bytes(16);rom[B21+0x482c:B21+_e]=_s[0x4000+0x82c:_e]
# ---- メニューから「スピードアップ」を消して項目を詰める
def _p(a,old,new):
    old,new=bytes.fromhex(old),bytes.fromhex(new);assert rom[B29+a:B29+a+len(old)]==old,(hex(a),rom[B29+a:B29+a+len(old)].hex());rom[B29+a:B29+a+len(new)]=new
_p(0x4f22,'3e02','3e01');_p(0x4f24,'fe03','fe02')
_p(0x5155,'fe01cce05e','fe01cc805f');_p(0x515a,'fe02cc805f','0000000000')
rom[B29+0x50b9:B29+0x50dd]=bytes(0x24)
rom[B29+0x5ee0:B29+0x5f0d]=bytes(0x2d)
_row=lambda r:B29+0x5500+r*20
_l=lambda r:bytes(rom[_row(r):_row(r)+20])
_k,_d=_l(11),_l(13)
rom[_row(6):_row(6)+20]=_k;rom[_row(8):_row(8)+20]=_d
for _i in(9,10,11,12,13):rom[_row(_i):_row(_i)+20]=b'\x0a'*20
