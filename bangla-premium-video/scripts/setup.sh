#!/usr/bin/env bash
# Installs what the pipeline needs. Safe to run again. setup.sh bn (default) | en | all | --no-asr MODELS dir: $BPV_MODELS or ~/.cache/bangla-premium-video
set -e
M="${BPV_MODELS:-$HOME/.cache/bangla-premium-video}"; mkdir -p "$M"
command -v ffmpeg >/dev/null || { (apt-get update -qq && apt-get install -y -qq ffmpeg) || { echo "ffmpeg is missing: install it and run again"; exit 1; }; }
pip install -q numpy scipy soundfile onnxruntime sherpa-onnx playwright 2>/dev/null || pip install -q --break-system-packages numpy scipy soundfile onnxruntime sherpa-onnx playwright
python3 -c "import cv2" 2>/dev/null || pip install -q opencv-python-headless 2>/dev/null || pip install -q --break-system-packages opencv-python-headless
python3 - <<'P' || python3 -m playwright install --with-deps chromium || python3 -m playwright install chromium
from playwright.sync_api import sync_playwright
with sync_playwright() as p: p.chromium.launch().close()
P
R=https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models
get(){ # download fully, test, then move into place, so a broken download is never mistaken for a finished one
  [ -e "$M/$1/.ok" ] && return 0; echo "downloading $1"; rm -rf "$M/$1"
  for n in 1 2 3 4 5; do curl -fSL -sS -C - --retry 3 -o "$M/$1.tar.bz2" "$R/$1.tar.bz2" && tar xjf "$M/$1.tar.bz2" -C "$M" && touch "$M/$1/.ok" && rm -f "$M/$1.tar.bz2" && return 0; echo "retry $n"; [ $n = 3 ] && rm -f "$M/$1.tar.bz2"; sleep 2; done
  echo "could not download $1"; return 1; }
[ -s "$M/rvm.onnx" ] || curl -fsSL -o "$M/rvm.onnx" https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
[ -s "$M/dpdfnet2_48khz_hr.onnx" ] || { curl -fsSL --retry 3 -o "$M/dpdf.part" https://github.com/k2-fsa/sherpa-onnx/releases/download/speech-enhancement-models/dpdfnet2_48khz_hr.onnx && mv "$M/dpdf.part" "$M/dpdfnet2_48khz_hr.onnx"; }
case "${1:-bn}" in
  --no-asr) ;;
  en) get sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8;;
  bn|all) get sherpa-onnx-streaming-zipformer-bn-vosk-2026-02-09; get sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12; [ "$1" = all ] && get sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8 || true;;
  *) echo "use: setup.sh [bn|en|all|--no-asr]"; exit 1;;
esac
echo "READY  models in $M"
