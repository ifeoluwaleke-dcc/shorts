#!/usr/bin/env bash
# One-time setup per session: Python deps + Kokoro voice model (GitHub release; HuggingFace is blocked).
set -e
TTS_DIR="${TTS_DIR:-/home/claude/tts}"
pip install --break-system-packages -q kokoro-onnx soundfile scipy numpy pillow
mkdir -p "$TTS_DIR"
cd "$TTS_DIR"
[ -s kokoro-v1.0.onnx ] || curl -sSL -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -s voices-v1.0.bin ]  || curl -sSL -o voices-v1.0.bin  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
ls -la "$TTS_DIR"
