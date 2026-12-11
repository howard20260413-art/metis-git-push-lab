#!/bin/bash
set -e

mkdir -p /srv/git/team-app.git /srv/git
git init --bare --initial-branch=main /srv/git/team-app.git
printf '{"passed": false, "branch": ""}\n' > /srv/git/push_state.json

TMP_DIR=$(mktemp -d)
cd "$TMP_DIR"
git init --initial-branch=main
git config user.email "lead@metis.local"
git config user.name "TeamLead"
mkdir -p src config

cat <<'EOF' > README.md
# Team App 專案說明

## 專案結構
- `README.md`：專案與協作規範說明
- `src/app.py`：主程式範例
- `config/settings.json`：專案設定檔

## 推送規定
1. **禁止**直接 `push` 到 `main` 分支。
2. 請先建立 `feature/<名稱>` 分支（例如 `feature/add-feature`）並完成 `commit`。
3. 將你的 `feature/<名稱>` 分支 `push` 至遠端伺服器。
EOF

cat <<'EOF' > src/app.py
def greet(name: str) -> str:
    return f"Hello, {name}!"


if __name__ == "__main__":
    print(greet("Team"))
EOF

cat <<'EOF' > config/settings.json
{
  "app_name": "team-app",
  "env": "staging"
}
EOF

git add README.md src/app.py config/settings.json
git commit -m "chore: 建立簡易專案基本架構"
git remote add origin /srv/git/team-app.git
git push -u origin main

cd /
rm -rf "$TMP_DIR"