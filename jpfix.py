# 日本版だけの直し（build.py から exec される）：起動画面・タイトルのGB・ステージ名・メニューの日本語化
from PIL import Image as _I,ImageDraw as _D,ImageFont as _FT
_ft=_FT.truetype('misaki.ttf',8)
FULL={c:chr(ord(c)+0xfee0) for c in '0123456789!()'}
def glyph(ch):
    im=_I.new('1',(8,8));_D.Draw(im).text((0,0),FULL.get(ch,ch),font=_ft,fill=1)
    r=[sum(128>>x for x in range(8) if im.getpixel((x,y))) for y in range(8)]; assert any(r),ch
    return r
B21=0x21*0x4000-0x4000;B29=0x29*0x4000-0x4000
def two(rows): # 上半分=色3、下半分=色1（元の見出し文字と同じ塗り）
    o=bytearray()
    for y,r in enumerate(rows): o+=bytes([r,r if y<4 else 0])
    return o
# ---- 起動画面
SM={c:0x84+i for i,c in enumerate('ABCDEFGHI')}
SM.update({'©':0x83,' ':0x9f})
SM.update(dict(zip('A B C D E F G H I J K L'.split(),range(0x84,0x90))))
SM.update(dict(zip('MNOPQRSTUVW',range(0x94,0x9f)))); SM.update({'Y':0xa3,'Z':0xa4}); SM.update({str(i):0xa5+i for i in range(10)})
_new=[];_slots=[(0x4530,0x8b00,13),(0x4620,0x8bd0,14)]
_txt=['マップ画面でSELECTを押すと','メニューが開きます']
extra='®'+''.join(dict.fromkeys(c for s in _txt for c in s if c not in SM)); assert len(extra)<=27
for i,c in enumerate(extra):
    SM[c]=0xb0+i; a=0x4530+i*16 if i<13 else 0x4620+(i-13)*16
    d=two([0x3c,0x42,0xb9,0xa5,0xb9,0xa5,0x42,0x3c] if c=='®' else glyph(c))
    assert not any(rom[B21+a:B21+a+16]),hex(a); rom[B21+a:B21+a+16]=d
_line=bytes([0xaf]*20)
rows={r:'' for r in range(9,20)}
rows.update({9:'  SUPER',10:'   DONKEY KONG® GB',11:'  ©  NINTENDO  1995',14:'  '+_txt[0],16:'     '+_txt[1]})
for r,s in rows.items(): rom[B21+0x4de0+r*20:B21+0x4de0+r*20+20]=bytes(SM[c] for c in s.ljust(20))
rom[B21+0x4de0+12*20:B21+0x4de0+13*20]=_line
# 追加した文字を読みこむ処理：$4c24 の ld hl,$9800 をここへの呼び出しにかえる
assert rom[B21+0x4c24:B21+0x4c27]==b'\x21\x00\x98' and not any(rom[B21+0x4c80:B21+0x4cc0])
rom[B21+0x4c24:B21+0x4c27]=b'\xcd\x80\x4c'
rom[B21+0x4c80:B21+0x4ca2]=bytes([0x21,0x30,0x45,0x11,0x00,0x8b,0x06,0xd0,0x2a,0x12,0x13,0x05,0x20,0xfa,   # 13文字
  0x21,0x20,0x46,0x06,0xe0,0x2a,0x12,0x13,0x05,0x20,0xfa,0x21,0x00,0x98,0x11,0xe0,0x4d,0xc9,0,0])          # 14文字
# ---- タイトルの「GB」：4行目(8〜12列)と5行目を同じパレットに
W3=B21+0x5000
if GBPAL==1:
    assert rom[W3+0xd32:W3+0xd35]==bytes([1,0x19,2]); rom[W3+0xd34]=1
else:
    # 終わりの ld hl,$9a09 / ld a,1 / ld (hl),a の前に、3行目の8〜11列をパレット2にする
    assert rom[W3+0xd92:W3+0xd98]==bytes([0x21,9,0x9a,0x3e,1,0x77]) and not any(rom[W3+0xdb2:W3+0xdf0])
    rom[W3+0xd92:W3+0xd98]=bytes([0xcd,0xb8,0xdd,0,0,0])
    rom[W3+0xdb8:W3+0xdcc]=bytes([0x21,0x68,0x98,0x01,4,2,0xcd,0x8f,0xdb,0x21,9,0x9a,0x01,1,1,0xc3,0x8f,0xdb,0,0])
# ---- 地図のステージ名（地図の順番＝説明書の順番）
NAMES='''ランビ・ジャングル 吹雪の山 ロープ・ジャングル1 海賊船1 タイヤ・ジャングル ロープの谷 海賊船2 ロープ・ジャングル2 雪山のタル置場 ワイルドスティング
クリッターの遺跡 海底遺跡1 サンゴの海 スリッパーの遺跡 海底遺跡2 ノーチラスの追跡 トルネードの遺跡 ボス・クランボー
ふもとの洞窟 モンキー・マウンテン1 リフト・アタック スピナーの洞窟 空中迷路 モンキー・マウンテン2 スカイ・ハイ ハードハット
バルーン・リフト 飛行船1 工事現場 飛行船2 ビル・クライム ボタンバレル オイル缶スラム キング・クルール'''.split()
assert len(NAMES)==34
IDS=[1,0,9,0xb,0xd,0xa,5,2,0x18,0x2b,3,0x10,4,7,0x1d,6,8,0x37,0x12,0x13,0x16,0x1f,0x17,0x1c,0x1a,0x20,0x11,0xf,0x15,0x19,0x14,0x1e,0x1b,0x39]
S6=B29+0x6000
def ntile(ch):
    o=bytearray()
    for r in glyph(ch): v=0xff^(r>>1); o+=bytes([v,v])   # 左に1ドットあける
    return o
def nslot(i): return (0x80+i)&0xff
rom[S6+16:S6+0xf3*16]=b'\xff'*(0xf2*16)
rom[S6+0xf3*16:S6+0xf7*16]=dx[0xa6000+0xf3*16:0xa6000+0xf7*16]
k=1
for n,s in enumerate(NAMES):
    rom[W3+0xc50+n*2:W3+0xc52+n*2]=bytes([nslot(k),len(s)])
    for ch in s: rom[S6+k*16:S6+k*16+16]=ntile(ch); k+=1
assert k<=0xf3,k
for i,ch in enumerate('みち'): rom[S6+(0xfa+i)*16:S6+(0xfb+i)*16]=ntile(ch)
# ---- メニューとステージ一覧
MM={' ':0x0a}; MM.update({str(i):i for i in range(10)}); MM.update({chr(65+i):0x0b+i for i in range(26)}); MM['!']=None; del MM['!']
S7=B29+0x7000
rom[S7:S7+0x800]=bytes(0x800); mk=[0]
def mc(s):
    o=[]
    for c in s:
        if c not in MM:
            assert mk[0]<128; MM[c]=0x80+mk[0]; g=glyph(c)
            rom[S7+mk[0]*16:S7+mk[0]*16+16]=bytes(x for r in g for x in(r,r)); mk[0]+=1
        o.append(MM[c])
    return bytes(o)
def mrow(a,s,n=20):
    b=mc(s); assert len(b)<=n,(s,len(b)); rom[B29+a:B29+a+n]=b.ljust(n,b'\x0a')
mrow(0x5514,' ステージリスト')
mrow(0x553c,' 見つけたボーナスステージと'); mrow(0x5550,' いちばん速いタイムを見る')
rom[B29+0x55dc:B29+0x55dc+14]=mc(' コングの色').ljust(14,b'\x0a')
mrow(0x5604,' DKとディディーの色を変える')
# 見出し「ワールド n」
assert rom[B29+0x57fe:B29+0x5806]==bytes.fromhex('0a21191c160e0a01')
rom[B29+0x57fe:B29+0x5806]=b'\x29\x0a'+mc('ワールド ')+b'\x01'
for w,s in enumerate(['海賊船がやってきた!','巨大遺跡','モンキー・マウンテン','大都会']):
    mrow(0x5988+w*40,' '*((20-len(s))//2)+s); mrow(0x5974+w*40,'')
# 1面目の一覧：説明書の順（タイヤ・ジャングル→ロープの谷）に入れかえ
a=B29+0x5210; r=bytes(rom[a:a+8]); assert (r[0],r[4])==(0xa,0xd); rom[a:a+8]=r[4:]+r[:4]
START=list(rom[B29+0x4108:B29+0x4110])
for p in range(8):
    n=[6,4,6,2,6,2,6,2][p]
    for q in range(n):
        lid=rom[B29+0x5200+p*32+q*4]; mrow(0x5a14+(START[p]+q)*20,NAMES[IDS.index(lid)])
if '-v' in sys.argv: print('地図の文字',k,'メニューの文字',mk[0],'起動画面',len(extra),START)
