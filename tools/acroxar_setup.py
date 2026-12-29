#!/usr/bin/env python3
"""ACROXAR 공통 설정 적용 (2·3번 기준, 2026-12-21 정리)

사용법:
  python3 acroxar_setup.py check          # 읽기만: 공통 설정과 다른 값 표시
  python3 acroxar_setup.py apply          # 공통 설정 적용 + 재부팅 + 재확인

- 캘리브레이션 값(나침반/가속도/자이로/RC 범위/호버 추력)은 건드리지 않는다.
- 시동이 걸려 있으면 아무것도 하지 않는다.
"""
import sys, time, glob
from pymavlink import mavutil

_o = mavutil.add_message
def _s(a, b, c):
    try: _o(a, b, c)
    except TypeError: a[b] = c
mavutil.add_message = _s

# 이름: (값, 설명)
COMMON = {
    # 기체
    "FRAME_CLASS":      (1,     "Quad"),
    "FRAME_TYPE":       (1,     "X"),
    "SERVO1_FUNCTION":  (33,    "모터1"),
    "SERVO2_FUNCTION":  (34,    "모터2"),
    "SERVO3_FUNCTION":  (35,    "모터3"),
    "SERVO4_FUNCTION":  (36,    "모터4"),
    # GPS / CAN / 텔레메트리 / 로그
    "GPS1_TYPE":        (1,     "GPS 자동"),
    "CAN_P1_DRIVER":    (1,     "CAN1 켬 (2·3번과 동일)"),
    "SERIAL1_BAUD":     (921,   "텔레메트리1 921600 (와이파이 모듈)"),
    "LOG_BACKEND_TYPE": (1,     "SD 로그만 (3이면 Logging failed)"),
    "LOG_DISARMED":     (1,     "시동 전에도 로그"),
    # 배터리 (4S)
    "BATT_CAPACITY":    (5200,  "배터리 용량 mAh"),
    "BATT_LOW_VOLT":    (14.0,  "부족 경고 3.5V/셀"),
    "BATT_CRT_VOLT":    (13.6,  "위험 3.4V/셀"),
    "BATT_FS_LOW_ACT":  (2,     "부족 시 RTL"),
    "BATT_FS_CRT_ACT":  (1,     "위험 시 Land"),
    "BATT_ARM_VOLT":    (14.8,  "시동 최소 전압"),
    # 비행 모드 / 스위치
    "FLTMODE1":         (0,     "Stabilize"),
    "FLTMODE2":         (0,     "Stabilize"),
    "FLTMODE3":         (2,     "AltHold"),
    "FLTMODE4":         (2,     "AltHold"),
    "FLTMODE5":         (5,     "Loiter"),
    "FLTMODE6":         (5,     "Loiter"),
    "RC6_OPTION":       (31,    "6번 킬스위치"),
    "RC7_OPTION":       (153,   "7번 아밍"),
    "RC8_OPTION":       (4,     "8번 RTL"),
    "BRD_SAFETY_DEFLT": (0,     "안전 스위치 해제"),
    # 조종 느낌
    "PILOT_Y_RATE":     (90,    "요 회전 90°/s"),
    "LOIT_SPEED_MS":    (5.0,   "Loiter 최대 5 m/s"),
    "LOIT_BRK_DELAY":   (0.0,   "브레이크 지연 0초"),
    "LOIT_BRK_ACC_M":   (1.25,  "브레이크 감속 1.25"),
}
NEED_REBOOT = {"FRAME_CLASS", "FRAME_TYPE", "CAN_P1_DRIVER", "SERIAL1_BAUD", "LOG_BACKEND_TYPE", "BRD_SAFETY_DEFLT", "GPS1_TYPE"}


def connect():
    dev = glob.glob('/dev/serial/by-id/usb-ArduPilot_*-if00')
    if not dev: sys.exit("FC USB 없음")
    m = mavutil.mavlink_connection(dev[0], baud=115200, source_system=255)
    t = time.time(); hb = None
    while time.time() - t < 10:
        x = m.recv_match(type='HEARTBEAT', blocking=True, timeout=1)
        if x and x.get_srcComponent() == 1 and x.type != 6: hb = x; break
    if not hb: sys.exit("heartbeat 없음")
    m.target_system = hb.get_srcSystem(); m.target_component = 1
    return m, hb, dev[0]


def banner(m):
    m.mav.command_long_send(m.target_system, 1, 42428, 0, 0, 0, 0, 0, 0, 0, 0)
    t = time.time(); out = []
    while time.time() - t < 2.5:
        x = m.recv_match(type='STATUSTEXT', blocking=True, timeout=0.5)
        if x and any(k in x.text for k in ('ArduCopter', 'FMUM', 'Frame')): out.append(x.text)
    return out


def get(m, n):
    for _ in range(5):
        m.mav.param_request_read_send(m.target_system, 1, n.encode(), -1)
        t = time.time()
        while time.time() - t < 1.5:
            x = m.recv_match(type='PARAM_VALUE', blocking=True, timeout=0.5)
            if x and x.param_id == n: return x.param_value, x.param_type
    return None, None


def setp(m, n, v, ty):
    for _ in range(5):
        m.mav.param_set_send(m.target_system, 1, n.encode(), float(v), ty or 9)
        t = time.time()
        while time.time() - t < 2:
            x = m.recv_match(type='PARAM_VALUE', blocking=True, timeout=0.5)
            if x and x.param_id == n: return x.param_value
    return None


def check(m):
    bad = []
    for n, (v, desc) in COMMON.items():
        cur, ty = get(m, n)
        ok = cur is not None and abs(cur - v) < 1e-3
        print(f"{'OK ' if ok else 'XX '} {n:18} 현재 {cur}  목표 {v}  ({desc})")
        if not ok: bad.append((n, cur, ty))
    return bad


def reboot(m):
    m.mav.command_long_send(m.target_system, 1, 246, 0, 1, 0, 0, 0, 0, 0, 0)
    m.close(); time.sleep(6)
    t = time.time()
    while time.time() - t < 60:
        try:
            m2, hb, _ = connect(); return m2
        except SystemExit:
            time.sleep(2)
    sys.exit("재부팅 후 연결 안 됨")


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'check'
    m, hb, dev = connect()
    print("장치:", dev.split('/')[-1]); [print(" ", s) for s in banner(m)]
    if hb.base_mode & 128: sys.exit("시동 걸려 있음 - 중단")
    bad = check(m)
    print(f"\n다른 값 {len(bad)}개")
    if mode != 'apply' or not bad: sys.exit(0)
    rounds = 0
    while bad and rounds < 3:
        rounds += 1
        for n, cur, ty in bad:
            v = COMMON[n][0]
            if cur is None:  # 아직 없는 파라미터 (재부팅 후 생김)
                continue
            r = setp(m, n, v, ty)
            print(f"SET {n:18} {cur} -> {r}")
        print("\n재부팅..."); m = reboot(m)
        bad = check(m)
        print(f"\n다른 값 {len(bad)}개 (회차 {rounds})")
    print("\n완료" if not bad else "\n남은 항목 확인 필요")
