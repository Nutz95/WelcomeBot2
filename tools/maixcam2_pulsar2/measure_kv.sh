#!/bin/bash
# Run on MaixCAM2. Load one mud and print KV / CMM.
set -euo pipefail
MUD="${1:?mud path}"
python3 /root/tmp/measure_kv.py "${MUD}"
