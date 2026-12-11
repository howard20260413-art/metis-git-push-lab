import html
import re
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

REPO = "/srv/git/team-app.git"
FILES = ["README.md", "src/app.py", "config/settings.json"]
FLAG = "FLAG{feature_branch_first_push}"


def git(*args):
    r = subprocess.run(["git", f"--git-dir={REPO}", *args], capture_output=True, encoding="utf-8")
    return r.stdout if r.returncode == 0 else ""


def pushed_branches():
    refs = git("for-each-ref", "--format=%(refname:short)", "refs/heads/feature/").split()
    return [b for b in refs if git("rev-list", "--count", f"main..{b}").strip() not in ("", "0")]


def check(branch, msg):
    if not re.fullmatch(r"feature/[A-Za-z0-9_-]+", branch):
        return "預覽：分支名稱不符規定，伺服器會擋下。"
    if not msg:
        return "預覽：請填寫 commit 訊息。"
    return "預覽通過。請到終端機實際 commit 並 push。"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        name = q.get("file", ["README.md"])[0]
        if name not in FILES:
            name = "README.md"
        links = "".join(f'<a href="/?file={f}">{f}</a> ' for f in FILES)
        note = check(q["branch"][0], q.get("msg", [""])[0]) if "branch" in q else ""
        done = pushed_branches()
        if done:
            status = f"<p class=ok>已收到 {html.escape(', '.join(done))}</p><p>通關憑證：<code>{FLAG}</code></p>"
        else:
            status = "<p>尚未收到含新 commit 的 feature 分支。</p>"
        page = f"""<!DOCTYPE html>
<html lang="zh-TW"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>team-app</title>
<style>:root{{color-scheme:light dark}}body{{font-family:system-ui,sans-serif;max-width:46rem;margin:2rem auto;padding:0 1rem}}
pre{{border:1px solid #8886;border-radius:6px;padding:1rem;overflow:auto}}a{{margin-right:1rem}}.ok{{color:#2a8a4a}}</style></head>
<body><h1>team-app</h1><p>Clone 路徑：<code>{REPO}</code></p>
<nav>{links}</nav><h3>{name}</h3><pre>{html.escape(git("show", "main:" + name))}</pre>
<h3>模擬提交（只做預覽）</h3>
<form><input name="branch" placeholder="分支名稱"> <input name="msg" placeholder="commit 訊息"> <button>檢查</button></form>
<p>{note}</p><h3>伺服器推送狀態</h3>{status}</body></html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode())

    def log_message(self, *args):
        pass


HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
