#!/bin/bash
timeout 300 python3 -u ~/PX4-Autopilot/Tools/px4_uploader.py --port "/dev/serial/by-id/*ACROXAR*,/dev/serial/by-id/*PODRISE*,/dev/serial/by-id/*BL*,/dev/serial/by-id/*PX4*" ~/FC_backup/ACROXAR_PX4_20261221/mobilitylab_acroxar-v6x_default.px4 2>&1 | grep -v "progress: [1-9]"
echo "flashed $(date +%T)"; sleep 3
until ls /dev/serial/by-id/ 2>/dev/null | grep -q PX4; do sleep 0.3; done
echo "PX4 up $(date +%T)"; sleep 1
sleep 25; timeout 150 python3 -u px4raw.py /dev/ttyACM0 "hardfault_log check" "dmesg" "px4io status" "top once"
echo "done $(date +%T)"
