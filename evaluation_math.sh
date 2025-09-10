#!/bin/bash

# 记录开始时间
start_time=$(date +%s)

# 检查是否提供了配置文件路径参数
if [ -z "$1" ]; then
  echo "Usage: $0 <config_file_path> [model_name]"
  echo "Default model_name: deepseek/deepseek-chat-v3-0324"
  exit 1
fi

# 构造完整路径
CONFIG_FILE="$1"
if [[ ! "$CONFIG_FILE" == /* ]]; then
  CONFIG_FILE="configs/$CONFIG_FILE"
fi

# 设置默认值和检查是否提供了MODEL_NAME参数
export MODEL_KEY=[YOUR_KEY]
export MODEL_ENDPOINT=[YOUR_BASE_URL]
export MODEL_NAME=${2:-deepseek/deepseek-chat-v3-0324}

echo "Using model: $MODEL_NAME"
echo "Using config file: $CONFIG_FILE"

# 使用更直接的方法启动评估程序，确保多进程正确初始化
DSPY_CACHEDIR=evaluation_mcp/.dspy_cache \
python -c "
import multiprocessing as mp
mp.set_start_method('spawn', True)
from MCPRadar.evaluation import main
main()
" \
--benchmark=MATH \
--dataset_mode=full \
--dataset_path=MCPRadar/Math/data/math.jsonl \
--file_path=evaluation_math \
--lm=$MODEL_NAME \
--lm_api_base=$MODEL_ENDPOINT \
--lm_api_key=$MODEL_KEY \
--num_threads=1 \
--config=$CONFIG_FILE

# 记录结束时间并计算总时间
end_time=$(date +%s)
execution_time=$((end_time - start_time))


echo ""
echo "==============================================="
echo "Total execution time: ${execution_time}s"
echo "Model used: $MODEL_NAME"
echo "Config file: $CONFIG_FILE"
echo "==============================================="