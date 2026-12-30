#!/bin/bash
# Run inside the Pulsar2 container. Check compiler, Python, and PATH.
set -euo pipefail
echo "PATH=${PATH}"
command -v pulsar2
pulsar2 version
command -v python3
python3 --version
