#!/bin/bash
set -eu
for video in bpe custom_tokens warmup; do
  ffmpeg -nostats -hide_banner -i "output/bpe/$video.mp4" \
    -vf 'blackdetect=d=0.01:pix_th=0.08:pic_th=0.98' \
    -af 'ebur128=peak=true,silencedetect=noise=-50dB:d=0.5' -f null - 2>"output/bpe/build/$video.scan"
done
uv run --no-sync python apps/ai/bpe/verify.py
(cd output/bpe && shasum -a 256 bpe.mp4 bpe.srt custom_tokens.mp4 custom_tokens.srt warmup.mp4 warmup.srt > build/output.sha256)
