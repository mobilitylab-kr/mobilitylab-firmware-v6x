#!/bin/bash
# soft-reboot N times; after each boot wait 45s, check hardfault + INS stack peak
N=${1:-15}
for i in $(seq 1 $N); do
  timeout 20 python3 px4raw.py /dev/ttyACM0 "reboot" >/dev/null 2>&1
  sleep 6
  t0=$(date +%s)
  until ls /dev/serial/by-id/ 2>/dev/null | grep -q PX4; do sleep 0.5; [ $(( $(date +%s)-t0 )) -gt 120 ] && { echo "[$i] NO USB after 120s"; exit 2; }; done
  sleep 50
  out=$(timeout 90 python3 px4raw.py /dev/ttyACM0 "hardfault_log check" "ver all" "ps" 2>&1)
  rc=$?
  if [ $rc -ne 0 ] || ! echo "$out" | grep -q "wq:INS0"; then
    echo "[$i] $(date +%T) SHELL DEAD/NO INS0 (rc=$rc) -> probable crash"; echo "$out" | tail -20; exit 1
  fi
  hf=$(echo "$out" | sed -n '/=== hardfault_log check/,/=== ver all/p' | grep -v -E "===|hardfault_log check|nsh>" | tr -d '\r' | grep -v '^\s*$')
  ins=$(echo "$out" | grep "wq:INS" | awk '{print $NF" "$(NF-1)" "$(NF-3)"/"$(NF-4)}' | sed 's/ 0x[0-9a-f]*//' | tr '\n' ' ')
  echo "[$i] $(date +%T) fault:[${hf:-none}] $(echo "$out" | grep wq:INS | awk '{printf "%s %s/%s  ", $(NF-1), $(NF-3), $(NF-4)}')"
done
echo "ALL $N OK"
