#!/usr/bin/env bash
# Push the committed code (HEAD) to a Hugging Face Space as ONE snapshot commit.
# Hugging Face rejects plain git pushes that contain binary files, so binary docs
# (e.g. docs/assets/*.png, not needed by the website) are left out of the snapshot.
#
# usage: scripts/deploy-hf-space.sh <hf-username>/<space-name>
set -euo pipefail

SPACE="${1:?usage: scripts/deploy-hf-space.sh <hf-username>/<space-name>}"
URL="https://huggingface.co/spaces/${SPACE}"
cd "$(git rev-parse --show-toplevel)"

if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  echo "มีไฟล์ที่ยังไม่ได้ commit — commit ก่อน แล้วค่อยรันใหม่ (สคริปต์นี้ deploy เฉพาะสิ่งที่ commit แล้ว)" >&2
  exit 1
fi

INDEX="$(mktemp)"
trap 'rm -f "$INDEX"' EXIT
export GIT_INDEX_FILE="$INDEX"
git read-tree HEAD
git ls-files | grep -iE '\.(png|jpe?g|gif|webp|ico|pdf)$' | while read -r f; do
  git rm --cached --quiet -- "$f"
done
TREE="$(git write-tree)"
unset GIT_INDEX_FILE
COMMIT="$(git commit-tree "$TREE" -m "Deploy QRCal ($(git rev-parse --short HEAD))")"

echo "กำลัง push ไป ${URL} (ใส่ username Hugging Face และใช้ access token สิทธิ์ Write เป็นรหัสผ่าน)"
# --force: the Space's own starter commit is replaced by this snapshot
git push --force "$URL" "${COMMIT}:refs/heads/main"
echo "เสร็จแล้ว ดูความคืบหน้าการ build ที่ ${URL} (แท็บ Logs)"
