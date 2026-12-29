#!/usr/bin/env python3
"""모터 순서 테스트 (프로펠러 제거!). A 앞오른 → B 뒤오른 → C 뒤왼 → D 앞왼, 7% 2초씩"""
import sys,time,glob
from pymavlink import mavutil
_o=mavutil.add_message
def _s(a,b,c):
    try: _o(a,b,c)
    except TypeError: a[b]=c
mavutil.add_message=_s
D=glob.glob('/dev/serial/by-id/usb-ArduPilot_*-if00')[0]; print(D.split('FMUM_')[-1][:6])
m=mavutil.mavlink_connection(D,baud=115200,source_system=255)
hb=None;t=time.time()
while time.time()-t<8:
    x=m.recv_match(type='HEARTBEAT',blocking=True,timeout=1)
    if x and x.get_srcComponent()==1 and x.type!=6: hb=x;break
if not hb or hb.base_mode&128: sys.exit("시동 걸림 또는 연결 없음 - 중단")
m.mav.request_data_stream_send(m.target_system,1,0,4,1)
v=0;t=time.time()
while time.time()-t<3:
    s=m.recv_match(type='SYS_STATUS',blocking=True,timeout=1)
    if s: v=max(v,s.voltage_battery/1000)
print("disarmed, batt V",v)
if v<13: sys.exit("배터리 전압 낮음 - 중단")
for seq,lbl in zip((1,2,3,4),["A 앞오른","B 뒤오른","C 뒤왼","D 앞왼"]):
    for tries in range(3):
        m.mav.command_long_send(m.target_system,1,209,0,seq,0,7,2,0,0,0)
        t=time.time();a=None
        while time.time()-t<1.5:
            a=m.recv_match(type='COMMAND_ACK',blocking=True,timeout=0.3)
            if a and a.command==209: break
            a=None
        if a: break
    print(f"--- {lbl} {time.strftime('%H:%M:%S')} ack={a and a.result}",flush=True)
    if a and a.result!=0:
        t=time.time()
        while time.time()-t<2:
            x=m.recv_match(type='STATUSTEXT',blocking=True,timeout=0.5)
            if x: print("TXT:",x.text)
        break
    mx=0;t=time.time()
    while time.time()-t<2.5:
        r=m.recv_match(type='SERVO_OUTPUT_RAW',blocking=True,timeout=0.5)
        if r: mx=max(mx,getattr(r,f'servo{[1,4,2,3][seq-1]}_raw'))
    print("    출력 최대 PWM",mx)
    time.sleep(2)
print("끝")
