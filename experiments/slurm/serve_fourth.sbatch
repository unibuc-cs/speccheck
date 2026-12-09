#!/bin/bash
# serve_fourth.sbatch: start Qwen/Qwen4-35B-A3B-FP8 as the main model.
#
# It needs what setup_qwen4.sh makes: an environment of its own with a vLLM
# that knows the model (~/speccheck/venv-qwen4) and the FP8 weights in
# ~/.cache/huggingface (60 GB on disk, 40 GB on a GPU).
#
# Submit (from ~/speccheck on the cluster):
#     sbatch serve_fourth.sbatch                  # 2 GPUs = 2 copies of the model
#     sbatch --gres=gpu:1 serve_fourth.sbatch
#
# Then, on your own machine:
#     ssh -N -L 18203:hpc-nodegpu01:18203 <user>@hpc-ctrl01.acc-ub.local
#     python -m speccheck path/to/spec.md --base-url http://localhost:18203/v1
#
#SBATCH --job-name=speccheck-qwen4
#SBATCH --partition=gpu
#SBATCH --gres=gpu:2
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=04:00:00
#SBATCH --output=serve_fourth_%j.log

MODEL=Qwen/Qwen4-35B-A3B-FP8
PORT=${PORT:-18203}

source "$HOME/speccheck/venv-qwen4/bin/activate"

# The same switches as in serve.sbatch: the node cannot compile CUDA kernels.
export VLLM_USE_DEEP_GEMM=0
export VLLM_USE_FLASHINFER_SAMPLER=0
export HF_HUB_OFFLINE=1

# The same key as the other servers on the cluster.
umask 077
if [ ! -s "$HOME/speccheck/api_key" ]; then
  python -c "import secrets; print(secrets.token_hex(16))" > "$HOME/speccheck/api_key"
fi
export VLLM_API_KEY=$(cat "$HOME/speccheck/api_key")

# --trust-remote-code       the model's tokenizer is code that comes with the weights
# --language-model-only     text only: the image and video parts are not loaded
# --reasoning-parser qwen4  keeps the model's thinking out of the answer field
# enable_thinking=false     answer directly, as Qwen's server does. Left to itself this
#                           model thinks before every answer: a short answer then takes
#                           362 tokens where 81 (2026-12-09)
# The window, the requests at once and the share of the GPU are those of serve.sbatch.
vllm serve "$MODEL" \
  --host 0.0.0.0 --port "$PORT" \
  --data-parallel-size "${SLURM_GPUS_ON_NODE:-1}" \
  --max-model-len 32768 \
  --max-num-seqs 128 \
  --gpu-memory-utilization "${GPU_MEMORY:-0.85}" \
  --trust-remote-code \
  --language-model-only \
  --enable-prefix-caching \
  --reasoning-parser qwen4 \
  --default-chat-template-kwargs '{"enable_thinking": false}'
