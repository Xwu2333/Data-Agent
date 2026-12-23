# Data Agents

![final_leaderboard.png](final_leaderboard.png)

## 离线结果

| 指标       | 提交版   |
|------------|----------|
| 分数 mean  | 0.8033   |
| 分数 std   | 0.0252   |
| 墙钟时间   | 48.6 min |
| 单task轮数 | 13.3     |
| run 数     | 10       |

> 指标惩罚系数设为0.1(即官方指标计算的λ值)  
> 轮数: 主Agent中LLM请求的次数

## 启动方式
### 1. 本地运行（uv）

#### 1.1 安装依赖

```bash
uv sync

# 准备本地 ASR 模型
bash src/data_agent_baseline/asr/prepare_models.sh
```

#### 2.2 执行任务

```bash
export DEFAULT_MODEL_API_URL="http://your-host:port/v1"
export DEFAULT_MODEL_API_KEY="your-key"
export DEFAULT_MODEL_NAME="your-model"

export INPUT_DIR="/path/to/input"
export OUTPUT_DIR="/path/to/output"
export TEMP_DIR="/path/to/temp"   # 临时/日志目录（可选，为空则用 /tmp/temp_<时间戳>）

# 启动 agent
uv run python src/data_agent_baseline/data_agent.py
```

#### 2.3 可运行示例脚本
```bash
export DEFAULT_MODEL_API_URL="https://llm-jdwvvv8xug40qmez.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
export DEFAULT_MODEL_API_KEY="..."
export DEFAULT_MODEL_NAME="qwen3.7-flash"

export INPUT_DIR="/Users/daniel/Documents/projects/Data-Agent/input"
export OUTPUT_DIR="/Users/daniel/Documents/projects/Data-Agent/output_$(date +%Y%m%d_%H%M%S)"

uv run python src/data_agent_baseline/data_agent.py --max-parallel=4
```

### 3. Docker 运行

> **运行前请先修改脚本里的具体设置**：
> - `build.sh`：镜像名 `IMAGE_NAME`、tag `TAG`、目标平台（`--platform`）。
> - `docker_run_all.sh`：默认镜像 tag `DEFAULT_IMAGE_TAG`、运行目录 `BASE_DIR`、
>   `input` 挂载路径，以及模型环境变量 `MODEL_API_URL` / `MODEL_API_KEY` / `MODEL_NAME`。
>
> 按自己的路径、模型地址和镜像 tag 改好后再执行下面的命令。

```bash
# 构建镜像（arm64 本地用 + amd64 分发用，输出到 ./dist）
bash build.sh

# 运行（挂载 input/output/temp/logs，并注入模型环境变量）
bash docker_run_all.sh [image-tag] [run-id]
# 例: bash docker_run_all.sh final
```

