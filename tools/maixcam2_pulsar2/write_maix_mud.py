"""Write a MaixCAM2 Qwen model.mud next to compiled axmodel files."""

import sys
from pathlib import Path


def write_mud(
    dest: Path,
    *,
    model_num: int,
    tokens_embed_num: int,
    tokens_embed_size: int,
    tokenizer_type: str,
    prefill_step_size: int,
) -> None:
    """Create model.mud for the MaixPy Qwen runtime."""
    text = "\n".join(
        [
            "[basic]",
            "type = axmodel",
            f"model_npu = qwen2_p{prefill_step_size}_l%d_together.axmodel",
            "model_vnpu =",
            "",
            "[extra]",
            "model_type = qwen2.5",
            "input_cache = true",
            "output_cache = true",
            f"model_num = {model_num}",
            "post_model = qwen2_post.axmodel",
            "tokens_embed = model.embed_tokens.weight.bfloat16.bin",
            f"tokens_embed_num = {tokens_embed_num}",
            f"tokens_embed_size = {tokens_embed_size}",
            "use_mmap_load_embed = true",
            "context = true",
            "tokenizer_url = http://127.0.0.1:12345",
            f"tokenizer_type = {tokenizer_type}",
            "",
            "[post_config]",
            "enable_temperature = true",
            "temperature = 0.9",
            "",
            "enable_repetition_penalty = false",
            "repetition_penalty = 1.2",
            "penalty_window = 20",
            "",
            "enable_top_p_sampling = false",
            "top_p = 0.8",
            "",
            "enable_top_k_sampling = true",
            "top_k = 10",
            "",
        ]
    )
    dest.write_text(text, encoding="utf-8")


def main() -> None:
    """Write model.mud using argv values from the rebuild config."""
    if len(sys.argv) != 7:
        raise SystemExit(
            "usage: write_maix_mud.py <dir> <layers> <vocab> <hidden> <tokenizer> <prefill_step>"
        )
    dest = Path(sys.argv[1]) / "model.mud"
    write_mud(
        dest,
        model_num=int(sys.argv[2]),
        tokens_embed_num=int(sys.argv[3]),
        tokens_embed_size=int(sys.argv[4]),
        tokenizer_type=sys.argv[5],
        prefill_step_size=int(sys.argv[6]),
    )
    print(dest)


if __name__ == "__main__":
    main()
