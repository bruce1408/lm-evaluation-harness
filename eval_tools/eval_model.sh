#!/bin/bash

model_name=Qwen/Qwen3-0.6B
model_name=google/gemma-3-4b-it

output_dir="./eval_results/${model_name}"

mkdir -p "$output_dir"

LM_EVAL="/home/bruce_ultra/.conda/envs/lightllm/bin/lm_eval"

"$LM_EVAL" --model hf \
    --model_args pretrained=/DataVault/checkpoints/${model_name},trust_remote_code=True,dtype=auto \
    --tasks mmlu_local \
    --device cuda:0 \
    --batch_size auto \
    --num_fewshot 5 \
    --output_path "$output_dir" \
    --log_samples
    