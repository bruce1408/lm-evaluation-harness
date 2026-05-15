#!/bin/bash
set -e

# ============================================================
#  通用 CSV 评测脚本
#  用法: 修改下方变量后直接运行
#  无需手动创建任何 YAML 文件
# ============================================================

# ---------- 用户配置区（改这里就行）----------

# 模型路径
MODEL_PATH="/DataVault/checkpoints/Qwen/Qwen3-0.6B"

# 数据目录（需包含 test/ 和 dev/ 子目录，里面放 *.csv）
DATA_DIR="/home/bruce_ultra/data/workspace/Quantization_Optimization/opencompass/data/mmlu"

# CSV 列名（MMLU 默认格式: question,choice_a,choice_b,choice_c,choice_d,answer）
COLUMN_NAMES="question,choice_a,choice_b,choice_c,choice_d,answer"

# 评测任务名（随便起）
TASK_NAME="csv_custom_mmlu"

# few-shot 数量
NUM_FEWSHOT=5

# 设备
DEVICE="cuda:0"

# batch_size (auto / auto:4 / 8 等)
BATCH_SIZE="auto"

# 限制测试数量（取消注释可限制样本数快速调试）
# LIMIT="--limit 50"

# ---------- 以下代码无需修改 ----------

TASK_DIR="/tmp/lm_eval_csv_task_$$"
mkdir -p "$TASK_DIR"
trap "rm -rf $TASK_DIR" EXIT

# 生成列名 YAML 数组
YAML_COLUMNS=$(python3 -c "
cols = '${COLUMN_NAMES}'.split(',')
print('[{}]'.format(', '.join(f'\"{c}\"' for c in cols)))
")

cat > "$TASK_DIR/_template.yaml" << 'YEOF'
dataset_path: csv
output_type: multiple_choice
test_split: test
fewshot_split: dev
doc_to_text: "{{question.strip()}}\nA. {{choice_a}}\nB. {{choice_b}}\nC. {{choice_c}}\nD. {{choice_d}}\nAnswer:"
doc_to_choice: ["A", "B", "C", "D"]
doc_to_target: answer
metric_list:
  - metric: acc
    aggregation: mean
    higher_is_better: true
metadata:
  version: 1.0
YEOF

cat > "$TASK_DIR/${TASK_NAME}.yaml" << YEOF
include: _template.yaml
task: ${TASK_NAME}
task_alias: custom
dataset_kwargs:
  column_names: ${YAML_COLUMNS}
  data_files:
    test: ${DATA_DIR}/test/*.csv
    dev: ${DATA_DIR}/dev/*.csv
YEOF

echo "=========================================="
echo "  Task: $TASK_NAME"
echo "  Model: $MODEL_PATH"
echo "  Data: $DATA_DIR"
echo "  Few-shot: $NUM_FEWSHOT"
echo "=========================================="

export HF_DATASETS_OFFLINE=1
LM_EVAL="/home/bruce_ultra/.conda/envs/lightllm/bin/lm_eval"

"$LM_EVAL" run --model hf \
    --model_args "pretrained=${MODEL_PATH},trust_remote_code=True,dtype=auto" \
    --tasks "$TASK_NAME" \
    --include_path "$TASK_DIR" \
    --device "$DEVICE" \
    --batch_size "$BATCH_SIZE" \
    --num_fewshot "$NUM_FEWSHOT" \
    ${LIMIT:+$LIMIT}
