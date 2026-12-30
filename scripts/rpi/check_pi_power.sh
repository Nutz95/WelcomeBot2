#!/bin/bash
# Print Raspberry Pi power / throttle state. Safe to re-run after a PSU change.
set -euo pipefail
echo "=== throttled ==="
vcgencmd get_throttled
echo "=== clocks ==="
vcgencmd measure_clock arm
vcgencmd measure_clock core
echo "=== temp / core volts ==="
vcgencmd measure_temp
vcgencmd measure_volts core
echo "=== dmesg voltage ==="
dmesg -T | grep -i voltage | tail -n 12 || true
echo "=== usb ==="
lsusb
echo "=== net ==="
ip -br addr
