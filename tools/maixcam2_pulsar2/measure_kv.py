"""Load one MaixCAM2 LLM mud and print KV / memory lines."""

import sys as py_sys

from maix import nn, sys


def main() -> None:
    """Load the mud path from argv and print cache plus CMM usage."""
    if len(py_sys.argv) != 2:
        raise SystemExit("usage: measure_kv.py /root/models/<name>/model.mud")
    mud = py_sys.argv[1]
    print("mud", mud)
    before = sys.memory_info()
    print("cmm_used_before", before["cmm_used"])
    model = nn.Qwen(mud)
    after = sys.memory_info()
    print("cmm_used_after", after["cmm_used"])
    print("cmm_total", after["cmm_total"])
    print("loaded", type(model).__name__)


if __name__ == "__main__":
    main()
