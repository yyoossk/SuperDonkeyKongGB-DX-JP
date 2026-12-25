a=open('jp.gb','rb').read();b=open('jpdx.gbc','rb').read();o=bytearray(b'PATCH');i=0;src=a+b'\0'*0
def d(i):return i>=len(a) or a[i]!=b[i]
# ROMの後ろ半分は中身のある所だけを書き、最後の1バイトで大きさを決める
def need(i):return (i<len(a) and a[i]!=b[i]) or (i>=len(a) and b[i]!=0) or i==len(b)-1
while i<len(b):
    if not need(i): i+=1;continue
    s=i;e=i+1;k=e
    while k<len(b) and k-e<6 and k-s<0xfff0:
        if need(k): e=k+1
        k+=1
    if s==0x454f46: s-=1
    o+=s.to_bytes(3,'big')+(e-s).to_bytes(2,'big')+b[s:e];i=e
o+=b'EOF';open('SuperDonkeyKongGB_FullColor.ips','wb').write(o)
r=bytearray(a);p=5
while o[p:p+3]!=b'EOF':
    q=int.from_bytes(o[p:p+3],'big');n=int.from_bytes(o[p+3:p+5],'big');p+=5
    if len(r)<q+n:r+=b'\0'*(q+n-len(r))
    r[q:q+n]=o[p:p+n];p+=n
import zlib;assert bytes(r)==b;print('IPS',len(o),'元CRC %08X 後CRC %08X'%(zlib.crc32(a),zlib.crc32(b)),len(b))
