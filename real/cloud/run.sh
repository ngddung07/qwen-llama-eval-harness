#!/usr/bin/env bash
# Record several Ollama models on a rented GPU server. Run it on the server, from this bundle's folder:
#   bash real/cloud/run.sh
# Settings (optional): MODELS="a b"  CASES=path  OUT=folder
set -uo pipefail
cd "$(dirname "$0")/../.."

MODELS=${MODELS:-"qwen2.5:3b qwen2.5:7b qwen2.5:14b qwen2.5:32b"}
CASES=${CASES:-real/mmlu/cases.json}
OUT=${OUT:-real/cloud/results}
API=http://127.0.0.1:11434
export OLLAMA_VERSION=0.40.26          # same version as the laptop runs
export OLLAMA_HOST=127.0.0.1:11434     # never reachable from the internet
mkdir -p "$OUT"

if ! command -v ollama >/dev/null; then
  if [ "$(id -u)" -eq 0 ]; then SUDO=; else SUDO=sudo; fi
  $SUDO apt-get update -qq && $SUDO apt-get install -y -qq zstd curl python3 pciutils || exit 1
  curl -fsSL https://ollama.com/install.sh | sh || exit 1
fi
if ! curl -fs -m 5 $API/api/version >/dev/null; then
  nohup ollama serve >"$OUT/ollama.log" 2>&1 &
  for _ in $(seq 60); do curl -fs -m 2 $API/api/version >/dev/null && break; sleep 1; done
fi
VERSION=$(curl -fs -m 5 $API/api/version | python3 -c 'import json,sys; print(json.load(sys.stdin)["version"])') || { echo "Ollama did not start"; exit 1; }
GPU=$(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -1)
HARDWARE="$GPU, Ollama $VERSION, ${WHERE:-cloud}"
echo "hardware: $HARDWARE"

failed=0
for model in $MODELS; do
  echo "== $model"
  name=${model//:/-}
  ollama pull "$model" >/dev/null 2>&1 || { echo "FAILED to pull $model"; failed=1; continue; }
  if python3 real/record_ollama.py "$model" "$HARDWARE" "$OUT/$name.json" "$CASES"; then
    ollama ps | tee "$OUT/$name.ps.txt"   # PROCESSOR should say 100% GPU
  else
    echo "FAILED to record $model"; failed=1
  fi
  ollama stop "$model" 2>/dev/null        # free the GPU for the next model
done
tar czf results.tgz "$OUT"
echo "finished, failed=$failed, results in $(pwd)/results.tgz"
exit $failed
