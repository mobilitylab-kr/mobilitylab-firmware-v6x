#!/usr/bin/env python3
"""사용법: python3 backup_params.py <번호>  → ~/FC_backup/ACROXAR<번호>_initial_<날짜>/ 에 전체 파라미터 저장"""
import sys,time,glob,os
from pymavlink import mavutil
_o=mavutil.add_message
def _s(a,b,c):
    try: _o(a,b,c)
    except TypeError: a[b]=c
mavutil.add_message=_s
N=sys.argv[1]; OUT=os.path.expanduser(f'~/FC_backup/ACROXAR{N}_initial_{time.strftime("%Y%m%d")}'); os.makedirs(OUT,exist_ok=True)
m=mavutil.mavlink_connection(glob.glob('/dev/serial/by-id/usb-ArduPilot_*-if00')[0],baud=115200,source_system=255)
while True:
    h=m.recv_match(type='HEARTBEAT',blocking=True,timeout=5)
    if h and h.get_srcComponent()==1 and h.type!=6: break
ts=m.target_system
for attempt in range(3):
    m.mav.param_request_list_send(ts,1)
    P={};total=None;t=time.time()
    while time.time()-t<60:
        x=m.recv_match(type='PARAM_VALUE',blocking=True,timeout=3)
        if x is None: break
        P[x.param_id]=(x.param_value,x.param_type); total=x.param_count
        if len(P)>=total: break
    if total and len(P)<total:
        for i in range(total): m.mav.param_request_read_send(ts,1,b'',i)
        t=time.time()
        while time.time()-t<20 and len(P)<total:
            x=m.recv_match(type='PARAM_VALUE',blocking=True,timeout=2)
            if x: P[x.param_id]=(x.param_value,x.param_type)
    print('params',len(P),'/',total)
    if total and len(P)>=total and total>100: break
else: sys.exit("백업 실패")
def fmt(v,ty): return str(int(round(v))) if ty in (1,2,3,4,5,6) else repr(float('%.7g'%v)) if v!=int(v) else str(int(v))
with open(f'{OUT}/ACROXAR{N}_전체파라미터_MissionPlanner.param','w') as f:
    for k in sorted(P): f.write(f'{k},{fmt(*P[k])}\n')
with open(f'{OUT}/ACROXAR{N}_전체파라미터_QGC.params','w') as f:
    f.write('# Onboard parameters for Vehicle 1\n#\n# Vehicle-Id Component-Id Name Value Type\n')
    for k in sorted(P): f.write(f'{ts}\t1\t{k}\t{fmt(*P[k])}\t{P[k][1]}\n')
print("saved",OUT)
