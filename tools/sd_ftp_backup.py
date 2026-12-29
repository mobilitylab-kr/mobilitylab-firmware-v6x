# Copy a whole ArduPilot SD card over MAVLink FTP, CRC-checked. usage: port outdir [list]
import sys,os,time,struct,zlib
from pymavlink import mavutil
port,out=sys.argv[1:3]; only=len(sys.argv)>3
m=mavutil.mavlink_connection(port); m.wait_heartbeat(timeout=15); seq=0
def send(op,off=0,data=b'',sess=0,size=None):
    global seq
    seq=(seq+1)&0xffff
    pl=struct.pack('<HBBBBBBI',seq,sess,op,len(data) if size is None else size,0,0,0,off)+data
    m.mav.file_transfer_protocol_send(0,m.target_system,m.target_component,list(pl.ljust(251,b'\0')))
def recv(t):
    r=m.recv_match(type='FILE_TRANSFER_PROTOCOL',blocking=True,timeout=t)
    if not r: return None
    b=bytes(r.payload); s,ss,op,sz,req,bc,_,off=struct.unpack('<HBBBBBBI',b[:12])
    return op,req,ss,bc,off,b[12:12+sz]
def call(op,**k):
    for _ in range(5):
        send(op,**k); t=time.time()
        while time.time()-t<k.get('wait',3):
            r=recv(1)
            if r and r[1]==op: return r
    return None
def crc(p,T=300):
    send(14,data=p.encode()); t=time.time()
    while time.time()-t<T:
        r=recv(2)
        if r and r[1]==14: return struct.unpack('<I',r[5][:4])[0] if r[0]==128 else None
def acrc(b): return zlib.crc32(b,0xffffffff)^0xffffffff
def ls(p):
    off=0;res=[]
    while True:
        r=call(3,off=off,data=p.encode())
        if r is None: raise SystemExit('list timeout '+p)
        if r[0]!=128: return res
        e=[x for x in r[5].split(b'\0') if x]
        if not e: return res
        off+=len(e); res+=[x.decode(errors='replace') for x in e]
def walk(p):
    for e in ls(p):
        if e[0]=='D':
            n=e[1:].split('\t')[0]
            if n in('.','..') or n.startswith('@'): continue
            os.makedirs(out+p+n,exist_ok=True); yield from walk(p+n+'/')
        elif e[0]=='F':
            n,s=e[1:].split('\t')[:2]; yield p+n,int(s)
def get(p,size):
    call(2); r=call(4,data=p.encode())
    if not r or r[0]!=128: return None
    ss=r[2]; size=struct.unpack('<I',r[5][:4])[0]; buf=bytearray(size); have=0; stall=0
    while have<size:
        send(15,off=have,sess=ss,size=239); prog=have
        while have<size:
            r=recv(1)
            if not r or r[0]!=128: break
            if r[1]!=15 or r[4]!=have: 
                if r[1]==15 and r[4]>have: break
                continue
            buf[have:have+len(r[5])]=r[5]; have+=len(r[5])
            if r[3]: break
        stall=stall+1 if have==prog else 0
        if stall>15: return None
    call(1,sess=ss); return bytes(buf)
fs=list(walk('/')); print(len(fs),'files',sum(s for _,s in fs)/1e6,'MB',flush=True)
if only: 
    for f in fs: print(*f)
    sys.exit()
bad=0
for p,s in sorted(fs,key=lambda x:x[1]):
    if os.path.exists(out+p) and os.path.getsize(out+p)==s and s>0: continue  # verified earlier
    t=time.time(); d=get(p,s); c=crc(p)
    ok=d is not None and len(d)==s and (acrc(d)==c or zlib.crc32(d)==c or zlib.crc32(d,0xffffffff)==c)
    if d is not None: open(out+p+('' if ok else '.UNVERIFIED'),'wb').write(d)
    bad+=not ok; print(p,s,'OK' if ok else 'BAD crc=%s'%c,f'{s/1e3/(time.time()-t):.0f}KB/s',flush=True)
print('DONE bad=',bad)
