#!/bin/bash
# Run inside the Pulsar2 container. Paths are under /data.
set -euo pipefail

INPUT_PATH="${1:?input path}"
OUTPUT_PATH="${2:?output path}"
MAX_CONTEXT="${3:?max context}"
PREFILL_LEN="${4:?prefill len}"
PREFILL_STEP="${5:?prefill step}"
CHIP_FLAG="${6:?chip flag}"
PARALLEL="${7:?parallel}"
WEIGHT_TYPE="${8:?weight type}"
HIDDEN_TYPE="${9:?hidden type}"
CHECK_LEVEL="${10:?check level}"
EMBED_SCRIPT="${11:-}"
DECODE_STEP="${12:--1}"

export FLOAT_MATMUL_USE_CONV_EU=1

pulsar2 llm_build2 \
  --input_path "${INPUT_PATH}" \
  --output_path "${OUTPUT_PATH}" \
  --hidden_state_type "${HIDDEN_TYPE}" \
  --weight_type "${WEIGHT_TYPE}" \
  --max_context "${MAX_CONTEXT}" \
  --prefill_len "${PREFILL_LEN}" \
  --prefill_step_size "${PREFILL_STEP}" \
  --decode_step_size "${DECODE_STEP}" \
  --chip "${CHIP_FLAG}" \
  --parallel "${PARALLEL}" \
  -c "${CHECK_LEVEL}"

if [[ -n "${EMBED_SCRIPT}" ]]; then
  EMBED_ROOT="$(cd "$(dirname "${EMBED_SCRIPT}")/.." && pwd)"
  sed -i 's/\r$//' "${EMBED_SCRIPT}" || true
  chmod +x "${EMBED_ROOT}/tools/fp32_to_bf16" || true
  (
    cd "${EMBED_ROOT}"
    bash tools/embed_process.sh "${INPUT_PATH}" "${OUTPUT_PATH}"
  )
fi
