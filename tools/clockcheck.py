# compare FC time_boot_ms rate vs host clock over N seconds
import os, sys, time, select, tty
from pymavlink.dialects.v20 import common as mav
fd=os.open(sys.argv[1], os.O_RDWR|os.O_NOCTTY|os.O_NONBLOCK); tty.setraw(fd)
M=mav.MAVLink(None, srcSystem=255, srcComponent=190); M.robust_parsing=True
os.write(fd, M.heartbeat_encode(6,8,0,0,0).pack(M))
N=float(sys.argv[2]) if len(sys.argv)>2 else 20
first=last=None; t0=time.time()
while time.time()-t0<N+6:
    r,_,_=select.select([fd],[],[],0.2)
    if not r: continue
    for m in (M.parse_buffer(os.read(fd,8192)) or []):
        if m.get_type()=='ATTITUDE':
            now=time.time()
            if first is None and now-t0>3: first=(now,m.time_boot_ms)
            last=(now,m.time_boot_ms)
    if first and last[0]-first[0]>=N: break
dh=last[0]-first[0]; df=(last[1]-first[1])/1000
print(f"host {dh:.2f}s  fc {df:.2f}s  ratio fc/host {df/dh:.4f}"); sys.stdout.flush()
os._exit(0)
