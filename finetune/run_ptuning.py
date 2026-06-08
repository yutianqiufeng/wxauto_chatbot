import os
import subprocess
from datetime import datetime

# 该脚本用于展示本项目的 P-Tuning 训练参数组织方式。
# 实际训练依赖 ChatGLM 官方/上游微调脚本，请先将其放到 UPSTREAM_FINETUNE_DIR 对应目录。

PRE_SEQ_LEN = 128
LR = 2e-2
MAX_SEQ_LEN = 2048
DEV_BATCH_SIZE = 1
GRAD_ACCUMULATION_STEPS = 16
MAX_STEP = 1000
SAVE_INTERVAL = 500

AUTORESUME_FROM_CHECKPOINT = "True"
DATESTR = datetime.now().strftime('%Y%m%d-%H%M%S')
RUN_NAME = "tool_alpaca_pt"

BASE_MODEL_PATH = os.getenv("BASE_MODEL_PATH", "PATH_TO_CHATGLM3_6B")
DATASET_PATH = os.getenv(
    "TRAIN_DATASET_PATH",
    os.path.join("finetune", "data_samples", "submit_sample.json"),
)
UPSTREAM_FINETUNE_DIR = os.getenv("UPSTREAM_FINETUNE_DIR", "PATH_TO_UPSTREAM_FINETUNE_DEMO")
OUTPUT_DIR = f"output\\{RUN_NAME}-{DATESTR}-{PRE_SEQ_LEN}-{LR}"

os.makedirs(OUTPUT_DIR, exist_ok=True)

command = f"python {os.path.join(UPSTREAM_FINETUNE_DIR, 'finetune.py')} " \
          f"--train_format multi-turn " \
          f"--train_file {DATASET_PATH} " \
          f"--max_seq_length {MAX_SEQ_LEN} " \
          f"--preprocessing_num_workers 1 " \
          f"--model_name_or_path {BASE_MODEL_PATH} " \
          f"--output_dir {OUTPUT_DIR} " \
          f"--per_device_train_batch_size {DEV_BATCH_SIZE} " \
          f"--gradient_accumulation_steps {GRAD_ACCUMULATION_STEPS} " \
          f"--max_steps {MAX_STEP} " \
          f"--logging_steps 1 " \
          f"--save_steps {SAVE_INTERVAL} " \
          f"--learning_rate {LR} " \
          f"--pre_seq_len {PRE_SEQ_LEN} " \
          f"--resume_from_checkpoint {AUTORESUME_FROM_CHECKPOINT} "

print("Training command:")
print(command)

if not os.path.exists(UPSTREAM_FINETUNE_DIR):
    print("Skip execution: UPSTREAM_FINETUNE_DIR does not exist.")
    raise SystemExit(0)

process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
stdout, stderr = process.communicate()

with open(os.path.join(OUTPUT_DIR, 'train.log'), 'wb') as f:
    f.write(stdout)

if stdout:
    print(stdout.decode('utf-8', errors='ignore'))

if stderr:
    print(stderr.decode('utf-8', errors='ignore'))
