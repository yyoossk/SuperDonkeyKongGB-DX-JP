R='b c d e h l (hl) a'.split();RR='bc de hl sp'.split();RP='bc de hl af'.split();CC='nz z nc c'.split()
ALU=['add a,','adc a,','sub ','sbc a,','and ','xor ','or ','cp ']
def one(m,p,pc):
    o=m[p];n=lambda:m[p+1];w=lambda:m[p+1]|m[p+2]<<8
    r=lambda:(pc+2+((n()^128)-128))&0xffff
    x,y,z=o>>6,o>>3&7,o&7
    if o==0xcb:
        c=n();a=c>>6;return 2,(['rlc','rrc','rl','rr','sla','sra','swap','srl'][c>>3&7]+' ' if a==0 else ['','bit','res','set'][a]+' %d,'%(c>>3&7))+R[c&7],None
    if x==1:return 1,('halt' if o==0x76 else 'ld %s,%s'%(R[y],R[z])),None
    if x==2:return 1,ALU[y]+R[z],None
    if x==0:
        if z==0:
            if y==0:return 1,'nop',None
            if y==1:return 3,'ld ($%04x),sp'%w(),('d',w())
            if y==2:return 2,'stop',None
            if y==3:return 2,'jr $%04x'%r(),('r',r())
            return 2,'jr %s,$%04x'%(CC[y-4],r()),('r',r())
        if z==1:
            return (3,'ld %s,$%04x'%(RR[y>>1],w()),('i',w())) if not y&1 else (1,'add hl,'+RR[y>>1],None)
        if z==2:return 1,['ld (bc),a','ld a,(bc)','ld (de),a','ld a,(de)','ldi (hl),a','ldi a,(hl)','ldd (hl),a','ldd a,(hl)'][y],None
        if z==3:return 1,('dec ' if y&1 else 'inc ')+RR[y>>1],None
        if z==4:return 1,'inc '+R[y],None
        if z==5:return 1,'dec '+R[y],None
        if z==6:return 2,'ld %s,$%02x'%(R[y],n()),None
        return 1,['rlca','rrca','rla','rra','daa','cpl','scf','ccf'][y],None
    if z==6:return 2,ALU[y]+'$%02x'%n(),None
    if z==7:return 1,'rst $%02x'%(y*8),None
    if z==1 and not y&1:return 1,'pop '+RP[y>>1],None
    if z==5 and not y&1:return 1,'push '+RP[y>>1],None
    if z==0 and y<4:return 1,'ret '+CC[y],None
    if z==2 and y<4:return 3,'jp %s,$%04x'%(CC[y],w()),('j',w())
    if z==4 and y<4:return 3,'call %s,$%04x'%(CC[y],w()),('c',w())
    s={0xc3:('jp',),0xcd:('call',)}
    if o==0xc3:return 3,'jp $%04x'%w(),('j',w())
    if o==0xcd:return 3,'call $%04x'%w(),('c',w())
    if o==0xe0:return 2,'ldh ($%02x),a'%n(),('h',n())
    if o==0xf0:return 2,'ldh a,($%02x)'%n(),('h',n())
    if o==0xea:return 3,'ld ($%04x),a'%w(),('d',w())
    if o==0xfa:return 3,'ld a,($%04x)'%w(),('d',w())
    if o==0xe8:return 2,'add sp,$%02x'%n(),None
    if o==0xf8:return 2,'ld hl,sp+$%02x'%n(),None
    d={0xc9:'ret',0xd9:'reti',0xe9:'jp hl',0xf9:'ld sp,hl',0xe2:'ld (c),a',0xf2:'ld a,(c)',0xf3:'di',0xfb:'ei'}
    return 1,d.get(o,'db $%02x'%o),None
def dis(m,p,end,pc):
    while p<end:
        n,t,ref=one(m+b'\0\0\0',p,pc);yield p,pc,n,t,ref;p+=n;pc+=n
if __name__=='__main__':
    import sys
    m=open(sys.argv[1],'rb').read();a=int(sys.argv[2],16);n=int(sys.argv[3],16)
    pc=int(sys.argv[4],16) if len(sys.argv)>4 else (a&0x3fff)+(0x4000 if a>=0x4000 else 0)
    for p,q,k,t,r in dis(m,a,a+n,pc):print('%05x %04x %-8s %s'%(p,q,m[p:p+k].hex(),t))
