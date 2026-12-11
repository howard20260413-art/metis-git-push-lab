#!/bin/bash
set -e
REPO=/srv/git/team-app.git
git init --bare --initial-branch=main "$REPO"
git config --system --add safe.directory "$REPO"
git config --system user.name "New Member"
git config --system user.email "member@metis.local"
git --git-dir="$REPO" config receive.autogc false

TMP=$(mktemp -d)
cd "$TMP"
git init --initial-branch=main
mkdir src config
cat > README.md <<'MD'
# team-app

## 專案結構
- src/app.py：主程式
- config/settings.json：設定檔

## 推送規定
1. 禁止直接 push 到 main。
2. 請建立 feature/<名稱> 分支（英數字、- 或 _）。
3. commit 後再 push 該分支。
MD
printf 'print("Hello, Team!")\n' > src/app.py
printf '{ "app_name": "team-app", "env": "staging" }\n' > config/settings.json
git add .
git commit -m "chore: init project"
git push "$REPO" main
cd /
rm -rf "$TMP"

# student 只能寫入 objects 與 refs，不能改 hooks 和設定
chown -R student:student "$REPO/objects" "$REPO/refs"
