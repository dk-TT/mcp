#!/bin/bash
 # 检查是否提供了配置文件路径参数
 if [ -z "$1" ]; then
   echo "Usage: $0 <config_file_path>"
   exit 1
 fi

 # 构造完整路径
 CONFIG_FILE="$1"
 if [[ ! "$CONFIG_FILE" == /* ]]; then
   CONFIG_FILE="configs/$CONFIG_FILE"
 fi

export MODEL_KEY=[YOUR_KEY]
export MODEL_ENDPOINT=[YOUR_BASE_URL]
export MODEL_NAME=qwen/qwen3-235b-a22b

# 使用更直接的方法启动评估程序，确保多进程正确初始化
DSPY_CACHEDIR=evaluation_mcp/.dspy_cache \
python -c "
import multiprocessing as mp
mp.set_start_method('spawn', True)
from MCPRadar.evaluation import main
main()
" \
--benchmark=GAIA \
--dataset_mode=full \
--dataset_path=MCPRadar/GAIA/data/gaia_dev_part.jsonl \
--file_path=evaluation_gaia \
--lm=$MODEL_NAME \
--lm_api_base=$MODEL_ENDPOINT \
--lm_api_key=$MODEL_KEY \
--num_threads=1 \
--config=$CONFIG_FILE
