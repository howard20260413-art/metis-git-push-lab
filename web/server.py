import html
import json
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, parse_qs, urlparse

REPO_PATH = "/srv/git/team-app.git"
STATUS_PATH = "/srv/git/push_state.json"
ALLOWED_FILES = ["README.md", "src/app.py", "config/settings.json"]


def read_repo_file(file_path: str) -> str:
    if file_path not in ALLOWED_FILES:
        return "不支援檢視此檔案"
    res = subprocess.run(
        ["git", f"--git-dir={REPO_PATH}", "show", f"main:{file_path}"],
        capture_output=True,
        text=True,
        check=False,
    )
    return res.stdout if res.returncode == 0 else f"無法讀取 {file_path}"


def read_status() -> dict:
    try:
        with open(STATUS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except OSError:
        return {"passed": False, "branch": ""}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        selected_file = params.get("file", ["README.md"])[0]
        if selected_file not in ALLOWED_FILES:
            selected_file = "README.md"

        content = html.escape(read_repo_file(selected_file))
        status = read_status()
        branch_name = html.escape(status.get("branch", ""))

        file_links = " | ".join(
            f'<a href="/?file={html.escape(f)}">{html.escape(f)}</a>'
            for f in ALLOWED_FILES
        )

        if status.get("passed"):
            status_html = (
                f'<p style="color:green;"><strong>已收到合法推送</strong>（分支：<code>{branch_name}</code>）</p>'
                f'<p>驗證憑證：<code>&lt;conceptual_placeholder&gt;</code></p>'
            )
        else:
            status_html = "<p>尚未收到符合規範的 <code>feature/</code> 分支推送。</p>"

        page = f"""<!DOCTYPE html>
<html lang="zh-TW">
<head><meta charset="UTF-8"><title>team-app · 專案檢視與模擬提交</title></head>
<body style="font-family: sans-serif; max-width: 820px; margin: 24px auto; padding: 0 16px;">
  <h1>team-app 專案模擬頁</h1>
  <p>Clone 路徑：<code>/srv/git/team-app.git</code></p>

  <h3>專案檔案檢視</h3>
  <p>{file_links}</p>
  <pre style="background:#f4f4f4; padding:12px; border-radius:6px;">{content}</pre>

  <h3>模擬提交檢查器（僅供分支與訊息預覽）</h3>
  <form method="POST" action="/simulate">
    <input type="text" name="branch" placeholder="例如 feature/dev" required>
    <input type="text" name="msg" placeholder="例如 feat: 更新訊息" required>
    <button type="submit">預覽提交檢查</button>
  </form>

  <h3>伺服器推送狀態</h3>
  {status_html}
</body>
</html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = parse_qs(self.rfile.read(length).decode("utf-8"))
        branch = data.get("branch", [""])[0].strip()
        msg = data.get("msg", [""])[0].strip()

        if branch in ("main", "master"):
            note = "模擬檢查：禁止直接推送至 main/master，請改用 feature/<名稱> 並在終端機執行 git push。"
        elif not branch.startswith("feature/"):
            note = "模擬檢查：分支名稱需以 feature/ 開頭，請在終端機建立分支並推送。"
        else:
            note = (
                f"模擬檢查通過（分支：{html.escape(branch)}，訊息：{html.escape(msg)}）。"
                "請在終端機實際執行 git clone / branch / push 更新伺服器狀態。"
            )

        body = f"<html><meta charset='utf-8'><body><p>{note}</p><a href='/'>返回專案頁</a></body></html>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8080), Handler).serve_forever()