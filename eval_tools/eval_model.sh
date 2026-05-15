#!/bin/bash

lm_eval --model hf \
    --model_args pretrained=/DataVault/checkpoints/Qwen/Qwen3-4B,trust_remote_code=True,dtype=auto \
    --tasks mmlu_local \
    --device cuda:0 \
    --batch_size auto \
    --num_fewshot 5