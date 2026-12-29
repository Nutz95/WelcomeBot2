"""Download one Hugging Face snapshot into a local directory."""

import sys

from huggingface_hub import snapshot_download


def main() -> None:
    """Download repo_id into local_dir from argv."""
    if len(sys.argv) != 3:
        raise SystemExit("usage: download_hf_snapshot.py <repo_id> <local_dir>")
    snapshot_download(repo_id=sys.argv[1], local_dir=sys.argv[2])


if __name__ == "__main__":
    main()
