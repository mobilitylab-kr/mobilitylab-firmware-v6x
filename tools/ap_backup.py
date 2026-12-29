import sys, time, os
from pymavlink import mavutil
port, outdir, tag = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(outdir, exist_ok=True)
m = mavutil.mavlink_connection(port, baud=115200)
hb = m.wait_heartbeat(timeout=20); print("HB sys", m.target_system, "type", hb.type, "autopilot", hb.autopilot)
m.mav.autopilot_version_request_send(m.target_system, m.target_component) if hasattr(m.mav,'autopilot_version_request_send') else None
m.mav.command_long_send(m.target_system, m.target_component, 520, 0, 1,0,0,0,0,0,0)
info=[]; t0=time.time()
while time.time()-t0<3:
    msg=m.recv_match(type=['AUTOPILOT_VERSION','STATUSTEXT'],blocking=True,timeout=1)
    if msg: info.append(str(msg)); print(msg)
m.mav.param_request_list_send(m.target_system, m.target_component)
params={}; total=None; last=time.time()
while time.time()-last<5:
    msg=m.recv_match(type='PARAM_VALUE',blocking=True,timeout=1)
    if not msg: continue
    last=time.time(); total=msg.param_count; params[msg.param_id]=(msg.param_value,msg.param_type)
    if total and len(params)>=total: break
# re-request missing
if total and len(params)<total:
    for i in range(total):
        pass
print("got",len(params),"of",total)
with open(f"{outdir}/{tag}_전체파라미터_MissionPlanner.param","w") as f:
    for k in sorted(params): f.write(f"{k},{params[k][0]:g}\n")
with open(f"{outdir}/{tag}_전체파라미터_QGC.params","w") as f:
    f.write("# Onboard parameters for Vehicle 1\n#\n# Vehicle-Id Component-Id Name Value Type\n")
    for k in sorted(params): f.write(f"1\t1\t{k}\t{params[k][0]:.18g}\t{params[k][1]}\n")
with open(f"{outdir}/{tag}_info.txt","w") as f: f.write("\n".join(info))
