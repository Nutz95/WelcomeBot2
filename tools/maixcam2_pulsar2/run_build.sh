#!/bin/bash
# Run inside the Pulsar2 container.
# Mounts: work dir -> /data, this tool dir -> /opt/wb
set -euo pipefail

MAX_CONTEXT="${1:?max context}"
CFG="${2:-/opt/wb/config.json}"
DATA="/data"

if [[ ! -f "${CFG}" ]]; then
  echo "missing ${CFG}" >&2
  exit 1
fi

eval "$(python3 - "${CFG}" "${MAX_CONTEXT}" <<'PY'
import json
import sys

cfg = json.load(open(sys.argv[1], encoding="utf-8"))
max_context = sys.argv[2]
chip_label = cfg["chip_label"]
chip_flag = "AX620E" if chip_label == "AX630C" else cfg["chip_flag"]
model_dir = cfg["model_dir_name"]
out_name = f"{model_dir}-{chip_label}-CTX{max_context}"
pairs = {
    "MODEL_DIR": model_dir,
    "OUT_NAME": out_name,
    "CHIP_FLAG": chip_flag,
    "PREFILL_LEN": str(cfg["prefill_len"]),
    "PREFILL_STEP": str(cfg["prefill_step_size"]),
    "DECODE_STEP": str(cfg["decode_step_size"]),
    "PARALLEL": str(cfg["parallel"]),
    "WEIGHT_TYPE": cfg["weight_type"],
    "HIDDEN_TYPE": cfg["hidden_state_type"],
    "CHECK_LEVEL": str(cfg["check_level"]),
    "MODEL_NUM": str(cfg["model_num"]),
    "VOCAB": str(cfg["tokens_embed_num"]),
    "HIDDEN": str(cfg["tokens_embed_size"]),
    "TOKENIZER": cfg["tokenizer_type"],
}
for key, value in pairs.items():
    print(f"{key}={value!r}")
PY
)"

INPUT_PATH="${DATA}/${MODEL_DIR}"
OUTPUT_PATH="${DATA}/${OUT_NAME}"
AX_BUILD="${DATA}/ax-llm-build"
LOG_PATH="${OUTPUT_PATH}/build.log"

if [[ ! -f "${INPUT_PATH}/config.json" ]]; then
  echo "missing HF model at ${INPUT_PATH}" >&2
  exit 1
fi

if [[ ! -f "${AX_BUILD}/tools/embed_process.sh" ]]; then
  echo "missing ${AX_BUILD}/tools/embed_process.sh" >&2
  echo "clone AXERA-TECH/ax-llm-build into the work dir on the host first" >&2
  exit 1
fi

mkdir -p "${OUTPUT_PATH}"
echo "build ${OUT_NAME} chip=${CHIP_FLAG} context=${MAX_CONTEXT} prefill=${PREFILL_LEN}/${PREFILL_STEP} decode_step=${DECODE_STEP}"

/opt/wb/build_llm.sh \
  "${INPUT_PATH}" \
  "${OUTPUT_PATH}" \
  "${MAX_CONTEXT}" \
  "${PREFILL_LEN}" \
  "${PREFILL_STEP}" \
  "${CHIP_FLAG}" \
  "${PARALLEL}" \
  "${WEIGHT_TYPE}" \
  "${HIDDEN_TYPE}" \
  "${CHECK_LEVEL}" \
  "${AX_BUILD}/tools/embed_process.sh" \
  "${DECODE_STEP}" \
  2>&1 | tee "${LOG_PATH}"

python3 /opt/wb/write_maix_mud.py \
  "${OUTPUT_PATH}" \
  "${MODEL_NUM}" \
  "${VOCAB}" \
  "${HIDDEN}" \
  "${TOKENIZER}" \
  "${PREFILL_STEP}"

rm -f \
  "${OUTPUT_PATH}/model.embed_tokens.weight.float32.bin" \
  "${OUTPUT_PATH}/model.embed_tokens.weight.npy"

echo "built ${OUTPUT_PATH}"
