#!/bin/bash
# serve_third.sbatch: start a third model, openai/gpt-oss-120b, as the main model.
#
# It is for the experiments that ask what the tool finds with another model in
# Qwen's place (research_log.md, E44 and E45). The model is already in
# ~/.cache/huggingface (61 GiB, 4-bit weights as OpenAI publishes them), so it
# never runs at the same time as another server of ours.
#
# Submit (from ~/speccheck on the cluster):
#     sbatch --time=02:00:00 serve_third.sbatch
#
# Then, on your own machine:
#     ssh -N -L 18202:hpc-nodegpu01:18202 <user>@hpc-ctrl01.acc-ub.local
#     python -m speccheck path/to/spec.md --base-url http://localhost:18202/v1
#
#SBATCH --job-name=speccheck-third
#SBATCH --partition=gpu
#SBATCH --gres=gpu:2
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=02:00:00
#SBATCH --output=serve_third_%j.log

MODEL=openai/gpt-oss-120b
# The cache holds this one snapshot and no name for it ("main"), and the server
# may not ask the network, so the snapshot is named.
REVISION=b5c939de8f754692c1647ca79fbf85e8c1e70f8a
PORT=${PORT:-18202}

source "$HOME/.venv/bin/activate"

# The same switches as in serve.sbatch: the node cannot compile CUDA kernels.
export VLLM_USE_DEEP_GEMM=0
export VLLM_USE_FLASHINFER_SAMPLER=0
export HF_HUB_OFFLINE=1
# This model's copies on two GPUs set up NCCL, the library GPUs talk through,
# also with one copy per GPU. On this node that fails ("NCCL error") unless
# two of its newer ways to share memory are switched off.
export NCCL_CUMEM_ENABLE=0
export NCCL_NVLS_ENABLE=0

# The same key as the other servers (they never run at once).
umask 077
if [ ! -s "$HOME/speccheck/api_key" ]; then
  python -c "import secrets; print(secrets.token_hex(16))" > "$HOME/speccheck/api_key"
fi
export VLLM_API_KEY=$(cat "$HOME/speccheck/api_key")

# --data-parallel-size      one full copy of the model per GPU (61 GiB of 80), as for Qwen
# --max-model-len 32768     the same window as Qwen's server
# --max-num-seqs 128        the same number of requests at once
# --enforce-eager, --attention-backend TRITON_ATTN, --moe-backend humming
#                           what this model needs on this node, where nothing can be
#                           compiled at startup (the options it was served with here before)
#
# This model always reasons before it answers, and the reasoning counts against
# the token limit of a request. (Qwen is served with its thinking off.) How long
# it reasons can only be set in a request ("reasoning_effort"); as a default of
# the server it changed nothing in a trial (8 answers: 1,882 tokens with the
# default set to "low", 960 with "low" in the request, 1,932 with "medium").
# speccheck sends no such setting, so the model reasons at its own default.
vllm serve "$MODEL" \
  --revision "$REVISION" \
  --host 0.0.0.0 --port "$PORT" \
  --data-parallel-size "${SLURM_GPUS_ON_NODE:-1}" \
  --max-model-len 32768 \
  --max-num-seqs 128 \
  --enforce-eager \
  --attention-backend TRITON_ATTN \
  --moe-backend humming \
  --gpu-memory-utilization "${GPU_MEMORY:-0.92}" \
  --no-enable-prefix-caching
