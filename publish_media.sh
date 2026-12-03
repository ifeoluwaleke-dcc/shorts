#!/usr/bin/env bash
# Copy finished MP4s into the public media repo, push, and print each direct download URL for Buffer.
# Usage: ./publish_media.sh build/zekkenjun_05_xxx.mp4 [more.mp4 ...]
set -e
MEDIA="${MEDIA_DIR:-/home/claude/shorts-media}"
REPO="ifeoluwaleke-dcc/shorts-media"
BRANCH="main"
mkdir -p "$MEDIA/videos"
for f in "$@"; do cp "$f" "$MEDIA/videos/"; done
cd "$MEDIA"
git checkout -q -B "$BRANCH" 2>/dev/null || true
git add videos
git -c user.name="zekkenjun-bot" -c user.email="noreply@anthropic.com" commit -q -m "Add $(for f in "$@"; do basename "$f"; done | tr '\n' ' ')" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || true
git -c push.negotiate=true push -q -u origin "$BRANCH"
for f in "$@"; do echo "https://raw.githubusercontent.com/$REPO/$BRANCH/videos/$(basename "$f")"; done
