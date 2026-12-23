export HF_ENDPOINT=https://hf-mirror.com
hf download HKUSTDial/DataSpace \
  --repo-type dataset \
  --local-dir DataSpace \
  data/ \
  release/DataSpace-Benchmark.zip \
  release/DataSpace-Benchmark.zip.sha256 

# hf download Qwen/Qwen3.5-4B \
#   --local-dir models/Qwen3.5-4B

# hf download mlx-community/Qwen3.5-35B-A3B-4bit \
#   --local-dir models/Qwen3.5-35B-A3B-4bit

# modelscope download --model Qwen/Qwen3.5-4B \
# --local_dir ./model/Qwen3-0.6B