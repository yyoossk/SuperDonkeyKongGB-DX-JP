#!/usr/bin/env python3
"""手持ちのROMと元パッチから、組み立てに使う3つのファイルを このフォルダーに作る
使い方: python3 prepare.py 海外版.gb 日本版.gb DKL_v1.01.ips"""
import sys,os,hashlib
us,jp,ips=[open(p,'rb').read() for p in sys.argv[1:4]]
assert hashlib.sha1(us).hexdigest()=='4e6d8f085ca197479d59912c1d58e4f3b40c28ac','海外版のROMがちがいます'
assert hashlib.sha1(jp).hexdigest()=='fca5ebc5eebc20b0088423631719fb2dc862b276','日本版のROMがちがいます'
assert hashlib.sha1(ips).hexdigest()=='87936d29c83b56a5f70026242f154e51a232759e','DKL_v1.01.ips がちがいます'
r=bytearray(us);i=5
while ips[i:i+3]!=b'EOF':
    o=int.from_bytes(ips[i:i+3],'big');n=int.from_bytes(ips[i+3:i+5],'big');i+=5
    if n:d=ips[i:i+n];i+=n
    else:d=ips[i+2:i+3]*int.from_bytes(ips[i:i+2],'big');i+=3
    if len(r)<o+len(d):r+=bytes(o+len(d)-len(r))
    r[o:o+len(d)]=d
for n,d in(('us.gb',us),('jp.gb',jp),('dx.gbc',r)):open(n,'wb').write(d)
print('us.gb / jp.gb / dx.gbc を作りました')
