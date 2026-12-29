# MAVLink shell over raw fd (pyserial/pymavlink open hangs on this board)
import os, sys, time, select, tty
from pymavlink.dialects.v20 import common as mav
fd=os.open(sys.argv[1], os.O_RDWR|os.O_NOCTTY|os.O_NONBLOCK); tty.setraw(fd)
M=mav.MAVLink(None, srcSystem=255, srcComponent=190); M.robust_parsing=True
def w(msg):
    b=msg.pack(M)
    try: os.write(fd,b)
    except BlockingIOError: pass
def pump(t, want_text=True):
    txt=b''; end=time.time()+t; msgs=[]
    while time.time()<end:
        r,_,_=select.select([fd],[],[],0.1)
        if not r:
            w(M.serial_control_encode(10, 2|4, 0, 0, 0, [0]*70)); continue
        for m in (M.parse_buffer(os.read(fd,8192)) or []):
            msgs.append(m)
            if m.get_type()=='SERIAL_CONTROL' and m.count:
                txt+=bytes(m.data[:m.count]); end=max(end,time.time()+0.5)
    return txt.decode(errors='replace'), msgs
w(M.heartbeat_encode(6,8,0,0,0))
_,ms=pump(1); print('msgs', len(ms), sorted(set(m.get_type() for m in ms))[:12], flush=True)
def send(s):
    b=s.encode()
    while b:
        c,b=b[:70],b[70:]; w(M.serial_control_encode(10, 2|4, 0, 0, len(c), list(c)+[0]*(70-len(c))))
send('\n'); pump(1)
for c in sys.argv[2:]:
    send(c+'\n'); t,_=pump(3); print('=== '+c); print(t, flush=True)
os._exit(0)
