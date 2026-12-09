#!/bin/bash
# The same server as serve.sbatch, started directly on a machine with GPUs,
# for a login that is not under the queue. Use it only on GPUs that are free
# (nvidia-smi), and stop it when you are done.
#
#     mkdir -p ~/speccheck && cd ~/speccheck
#     GPUS=0,1 nohup bash serve_direct.sh > serve_direct.log 2>&1 &
#
# It answers on the machine itself only (127.0.0.1), so from your own machine:
#
#     ssh -N -L 18300:127.0.0.1:18300 <user>@<machine>
#
# and point speccheck at http://localhost:18300/v1 with OPENAI_API_KEY set to
# the content of ~/speccheck/api_key_18300. To stop the server:
#
#     kill $(cat ~/speccheck/serve_direct.pid)
#
# GPUS         the GPUs to use, as nvidia-smi numbers them (required)
# VENV         the Python environment with vLLM (default ~/.venv)
# PORT         default 18300
# GPU_MEMORY   the share of each GPU's memory to take (default 0.85)
# MODEL        default Qwen/Qwen3.8-27B-FP8. The two other models it can start:
#              openai/gpt-oss-120b, the third model of experiment E45 (it needs
#              GPU_MEMORY=0.92), and Qwen/Qwen4-35B-A3B-FP8 (it needs
#              VENV=~/speccheck/venv-qwen4, which setup_qwen4.sh makes)

MODEL=${MODEL:-Qwen/Qwen3.8-27B-FP8}
PORT=${PORT:-18300}
GPUS=${GPUS:?name the GPUs to use, for example GPUS=0,1}
source "${VENV:-$HOME/.venv}/bin/activate"

export CUDA_VISIBLE_DEVICES=$GPUS
# See serve.sbatch for these three: no GPU kernel is compiled at start.
export VLLM_USE_DEEP_GEMM=0
export VLLM_USE_FLASHINFER_SAMPLER=0
export HF_HUB_OFFLINE=1

# A fresh random key, passed through the environment so that it does not show up in `ps`.
umask 077
mkdir -p "$HOME/speccheck"
export VLLM_API_KEY=$(python -c "import secrets; print(secrets.token_hex(16))")
echo "$VLLM_API_KEY" > "$HOME/speccheck/api_key_$PORT"
echo $$ > "$HOME/speccheck/serve_direct.pid"

# What each model needs is explained in its own script: serve.sbatch for Qwen,
# serve_third.sbatch for the third model, serve_fourth.sbatch for Qwen4.
if [ "$MODEL" = openai/gpt-oss-120b ]; then
  export NCCL_CUMEM_ENABLE=0
  export NCCL_NVLS_ENABLE=0
  OPTIONS=(--revision b5c939de8f754692c1647ca79fbf85e8c1e70f8a --enforce-eager
           --attention-backend TRITON_ATTN --moe-backend humming --no-enable-prefix-caching)
elif [ "$MODEL" = Qwen/Qwen4-35B-A3B-FP8 ]; then
  # On two GPUs the start fails with "NCCL error ... NVLS" without these two, as for the third model (2026-12-09).
  export NCCL_CUMEM_ENABLE=0
  export NCCL_NVLS_ENABLE=0
  OPTIONS=(--trust-remote-code --language-model-only --enable-prefix-caching --reasoning-parser qwen4
           --default-chat-template-kwargs '{"enable_thinking": false}')
else
  OPTIONS=(--gdn-prefill-backend triton --enable-prefix-caching --reasoning-parser qwen3
           --default-chat-template-kwargs '{"enable_thinking": false}'
           --limit-mm-per-prompt '{"image": 0, "video": 0}')
fi

# One copy of the model for each GPU named; window and requests at once as in serve.sbatch.
exec vllm serve "$MODEL" \
  --host 127.0.0.1 --port "$PORT" \
  --data-parallel-size "$(echo "$GPUS" | tr ',' '\n' | wc -l)" \
  --max-model-len 32768 \
  --max-num-seqs 128 \
  --gpu-memory-utilization "${GPU_MEMORY:-0.85}" \
  "${OPTIONS[@]}"
