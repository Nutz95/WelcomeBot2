# MaixCAM2 Pulsar2 rebuild

Compile Qwen2.5 Instruct packs for MaixCAM2 (AX630C) with a chosen context.

[`config.json`](config.json) is the Qwen2.5-1.5B-Instruct rebuild. [`config.qwen25-0.5b.json`](config.qwen25-0.5b.json) is the Qwen2.5-0.5B-Instruct rebuild. Pass `-ConfigPath` to keep both packs in the same work dir.

Pulsar2 `--chip` has no `AX630C` value. This tooling maps `chip_label=AX630C` to `--chip AX620E`.

Edit the matching config file to change context sizes, prefill, decode step, quantization, or Pulsar2 version.

PowerShell launchers only mount folders and start a Linux script. The compile itself runs as `/opt/wb/run_build.sh` inside the Pulsar2 container.

```powershell
.\tools\maixcam2_pulsar2\Load-Pulsar2Image.ps1
.\tools\maixcam2_pulsar2\Download-HfModel.ps1
.\tools\maixcam2_pulsar2\Build-MaixCam2Llm.ps1 -MaxContext 4096
.\tools\maixcam2_pulsar2\Rebuild-MaixCam2Llm.ps1
.\tools\maixcam2_pulsar2\Measure-MaixCam2Kv.ps1 -MudPath /root/models/Qwen2.5-1.5B-Instruct/model.mud

.\tools\maixcam2_pulsar2\Rebuild-MaixCam2Llm.ps1 -ConfigPath config.qwen25-0.5b.json
```

Work files stay under `.cache/maixcam2_pulsar2` (gitignored). Docker must be running.

The Pulsar2 image entrypoint is `/bin/bash` and the image has no `git`. The host clones `ax-llm-build` with `core.autocrlf=false`, then `run_build.sh` runs embed through `bash` after stripping CR bytes.

The official Sipeed pack measured on this camera uses `kv_cache_num=1023`. WelcomeBot dialogue prompts need about 3400 tokens, so 4096 is the rebuild size.

`max_context=8192` fails on AX620E / AX630C: Pulsar2 stores RoPE tables of shape `(8191, 64)` and the NPU tiler rejects them (`max_mem_size=2453248`). `decode_step_size` does not shrink those tables. 4096 compiled; a 4608 probe passed the tiler.

The first 4096 pack used `prefill_len=1024` and the default decode split. MaixPy then saw 10 NPU groups per layer, `kv_cache_num=2047`, and `AX_ENGINE_CreateHandle` failed after 20 loaded axmodels.

A later pack with `prefill_len=512`, `prefill_step_size=128`, and `decode_step_size=-1` loaded with `kv_cache_num=4095` and generated French text. Short `send()` calls still crashed: MaixPy picked the 128-token prefill group after the 21-token system prompt, then copied a full 128-token KV block at offset 21.

`prefill_step_size=256` removes that 128 group, but `prefill_len=512` only exposed groups `1/256`. After the 21-token system prompt, MaixPy then computed `ALIGN_DOWN(256-21, 256)=0` and rejected the next turn. The working pack uses `prefill_len=1024` and `prefill_step_size=256`: it loads with `kv_cache_num=4095`, keeps about 887 MB CMM free, and answers a short French prompt. MaixPy currently reports `prefill_max_token_num=768` for that pack.
