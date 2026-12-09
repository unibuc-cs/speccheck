#!/bin/bash
# What the model Qwen/Qwen4-35B-A3B needs on a machine, made once: a Python
# environment of its own with a vLLM that knows the model, and the FP8 weights.
#
#     mkdir -p ~/speccheck && cd ~/speccheck
#     nohup bash setup_qwen4.sh > setup_qwen4.log 2>&1 &
#
# The vLLM that serves our other models (0.31.0) has no implementation of this
# model. The vLLM recipe for it asks for 0.36.0 or newer, which on 2026-12-09
# is the nightly build (recipes.vllm.ai/Qwen/Qwen4-35B-A3B). The environment is
# ~/speccheck/venv-qwen4; nothing else on the machine is changed.
#
# BACKEND   the build of PyTorch: `auto` on a machine with a GPU (the default).
#           A login node has no GPU, and `auto` would take the CPU build there:
#           name the one that the GPU node needs, BACKEND=cu132.
#
# The weights go to the Hugging Face cache (60 GB). The download can be started
# again: it goes on where it stopped.
set -e
cd "$HOME/speccheck"
UV="$HOME/.local/bin/uv"

[ -d venv-qwen4 ] || "$UV" venv venv-qwen4 --python 3.12
source venv-qwen4/bin/activate
"$UV" pip install -U vllm --torch-backend="${BACKEND:-auto}" --extra-index-url https://wheels.vllm.ai/nightly
python -c "import vllm, torch; print('vllm', vllm.__version__, 'torch', torch.__version__)"
echo INSTALL_DONE

hf download Qwen/Qwen4-35B-A3B-FP8 > hf_download.log 2>&1
echo DOWNLOAD_DONE
