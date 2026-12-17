# -*- coding: utf-8 -*-
"""PM Demo Studio — 本地服务。零第三方依赖，python3 app.py 启动。"""
import json
import os
import re
import sys
import time
import uuid
import urllib.request
import urllib.error
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, unquote

import engine
import demo

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
PROJ_DIR = os.path.join(DATA, "projects")
VER_DIR = os.path.join(DATA, "versions")
SETTINGS_F = os.path.join(DATA, "settings.json")
STATIC = os.path.join(ROOT, "static")
PORT = int(os.environ.get("PORT", "8765"))

for d in (DATA, PROJ_DIR, VER_DIR):
    os.makedirs(d, exist_ok=True)


def seed_sample():
    """首次启动（无任何项目）时，导入内置示例项目，保证克隆后开箱即用。"""
    seed_dir = os.path.join(ROOT, "seed")
    src = os.path.join(seed_dir, "project.json")
    if not os.path.exists(src) or any(fn.endswith(".json") for fn in os.listdir(PROJ_DIR)):
        return
    try:
        with open(src, encoding="utf-8") as f:
            p = json.load(f)
        save_json(os.path.join(PROJ_DIR, p["id"] + ".json"), p)
        vsrc = os.path.join(seed_dir, "versions")
        vdst = os.path.join(VER_DIR, p["id"])
        if os.path.isdir(vsrc):
            os.makedirs(vdst, exist_ok=True)
            for fn in os.listdir(vsrc):
                if fn.endswith(".html"):
                    with open(os.path.join(vsrc, fn), encoding="utf-8") as f:
                        html_text = f.read()
                    with open(os.path.join(vdst, fn), "w", encoding="utf-8") as f:
                        f.write(html_text)
        print("已导入内置示例项目：", p.get("name"))
    except Exception as e:
        print("示例项目导入失败（不影响使用）：", e)


# ---------------- 存储 ----------------
def load_json(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default


def save_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def proj_path(pid):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{4,40}", pid or ""):
        return None
    return os.path.join(PROJ_DIR, pid + ".json")


def load_proj(pid):
    p = proj_path(pid)
    return load_json(p, None) if p else None


def save_proj(proj):
    proj["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    save_json(proj_path(proj["id"]), proj)


def settings():
    return load_json(SETTINGS_F, {"base_url": "", "api_key": "", "model": "", "enabled": False})


# ---------------- LLM（OpenAI 兼容接口，可选） ----------------
def llm_chat(messages, max_tokens=8000, temperature=0.4):
    s = settings()
    if not (s.get("enabled") and s.get("api_key") and s.get("base_url") and s.get("model")):
        raise RuntimeError("LLM 未配置")
    url = s["base_url"].rstrip("/") + "/chat/completions"
    payload = json.dumps({"model": s["model"], "messages": messages,
                          "max_tokens": max_tokens, "temperature": temperature}).encode()
    req = urllib.request.Request(url, data=payload, headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + s["api_key"]})
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read().decode())
    return data["choices"][0]["message"]["content"]


def llm_available():
    s = settings()
    return bool(s.get("enabled") and s.get("api_key") and s.get("base_url") and s.get("model"))


def strip_fence(text):
    text = text.strip()
    m = re.search(r"```(?:html|json|markdown|md)?\s*([\s\S]*?)```", text)
    return (m.group(1) if m else text).strip()


def answers_brief(proj):
    lines = []
    for d in engine.QUESTION_BANK:
        for q in d["questions"]:
            a = proj.get("answers", {}).get(q["id"])
            if isinstance(a, dict) and a.get("text"):
                lines.append(f"[{d['name']}] {q['text']} → {a['text']}")
    return "\n".join(lines)


# ---------------- HTTP ----------------
class Handler(BaseHTTPRequestHandler):
    server_version = "PMDemoStudio/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("[%s] %s\n" % (time.strftime("%H:%M:%S"), fmt % args))

    # ---- helpers ----
    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_html(self, text, code=200, download=None):
        body = text.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        if download:
            self.send_header("Content-Disposition", f'attachment; filename="{download}"')
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_text(self, text, ctype="text/plain; charset=utf-8", download=None):
        body = text.encode()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        if download:
            self.send_header("Content-Disposition", f'attachment; filename="{download}"')
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_body(self):
        n = int(self.headers.get("Content-Length", "0") or 0)
        if n <= 0:
            return {}
        try:
            return json.loads(self.rfile.read(n).decode())
        except Exception:
            return {}

    def err(self, msg, code=400):
        self.send_json({"error": msg}, code)

    # ---- routes ----
    def do_GET(self):
        u = urlparse(self.path)
        path = unquote(u.path)
        try:
            if path in ("/", "/index.html"):
                return self.serve_static("index.html")
            if path.startswith("/static/"):
                return self.serve_static(path[len("/static/"):])
            if path == "/api/bank":
                return self.send_json({"dims": engine.bank_public(), "llm": llm_available()})
            if path == "/api/settings":
                s = settings()
                key = s.get("api_key", "")
                s = dict(s, api_key_masked=(key[:4] + "****" + key[-4:]) if len(key) > 8 else ("已设置" if key else ""))
                s.pop("api_key", None)
                return self.send_json(s)
            if path == "/api/projects":
                items = []
                for fn in os.listdir(PROJ_DIR):
                    if fn.endswith(".json"):
                        p = load_json(os.path.join(PROJ_DIR, fn), None)
                        if p:
                            items.append({"id": p["id"], "name": p["name"], "client": p.get("client", ""),
                                          "platform": p.get("platform", "web"), "updated_at": p.get("updated_at", ""),
                                          "score": engine.completeness(p)["score"],
                                          "versions": len(p.get("versions", []))})
                items.sort(key=lambda x: x["updated_at"], reverse=True)
                return self.send_json({"projects": items})
            m = re.fullmatch(r"/api/projects/([\w-]+)", path)
            if m:
                p = load_proj(m.group(1))
                if not p:
                    return self.err("项目不存在", 404)
                return self.send_json({"project": p, "completeness": engine.completeness(p),
                                       "followups": engine.active_followups(p)})
            m = re.fullmatch(r"/api/projects/([\w-]+)/prd\.md", path)
            if m:
                p = load_proj(m.group(1))
                if not p or not p.get("prd_md"):
                    return self.err("请先生成 PRD", 404)
                return self.send_text(p["prd_md"], "text/markdown; charset=utf-8",
                                      download=f"PRD-{p['name']}.md")
            m = re.fullmatch(r"/preview/([\w-]+)/(\d+)", path)
            if m:
                f = os.path.join(VER_DIR, m.group(1), f"v{m.group(2)}.html")
                if not os.path.exists(f):
                    return self.err("版本不存在", 404)
                with open(f, encoding="utf-8") as fh:
                    html_text = fh.read()
                if "download=1" in (u.query or ""):
                    p = load_proj(m.group(1)) or {"name": "demo"}
                    return self.send_html(html_text, download=f"Demo-{p['name']}-v{m.group(2)}.html")
                return self.send_html(html_text)
            return self.err("Not Found", 404)
        except Exception as e:
            return self.err(f"服务异常：{e}", 500)

    def do_POST(self):
        path = unquote(urlparse(self.path).path)
        body = self.read_body()
        try:
            if path == "/api/projects":
                pid = uuid.uuid4().hex[:12]
                p = {"id": pid, "name": body.get("name") or "未命名项目",
                     "client": body.get("client", ""), "platform": body.get("platform", "web"),
                     "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                     "answers": {}, "features": [], "out_scope": [], "prd_md": "",
                     "feedback": [], "versions": []}
                save_proj(p)
                return self.send_json({"project": p})
            if path == "/api/settings/test":
                try:
                    out = llm_chat([{"role": "user", "content": "回复两个字：正常"}], max_tokens=2000)
                    return self.send_json({"ok": True, "reply": out[:100]})
                except Exception as e:
                    return self.send_json({"ok": False, "error": str(e)})
            m = re.fullmatch(r"/api/projects/([\w-]+)/extract", path)
            if m:
                return self.extract(m.group(1), body)
            m = re.fullmatch(r"/api/projects/([\w-]+)/synthesize", path)
            if m:
                return self.synthesize(m.group(1))
            m = re.fullmatch(r"/api/projects/([\w-]+)/generate", path)
            if m:
                return self.generate(m.group(1), body)
            m = re.fullmatch(r"/api/projects/([\w-]+)/feedback", path)
            if m:
                p = load_proj(m.group(1))
                if not p:
                    return self.err("项目不存在", 404)
                p["feedback"].append({"id": uuid.uuid4().hex[:8], "text": body.get("text", ""),
                                      "feature_id": body.get("feature_id", ""),
                                      "created_at": time.strftime("%Y-%m-%d %H:%M"), "done": False})
                save_proj(p)
                return self.send_json({"project": p})
            return self.err("Not Found", 404)
        except Exception as e:
            return self.err(f"服务异常：{e}", 500)

    def do_PUT(self):
        path = unquote(urlparse(self.path).path)
        body = self.read_body()
        try:
            if path == "/api/settings":
                s = settings()
                for k in ("base_url", "model", "enabled"):
                    if k in body:
                        s[k] = body[k]
                if body.get("api_key"):
                    s["api_key"] = body["api_key"]
                save_json(SETTINGS_F, s)
                return self.send_json({"ok": True})
            m = re.fullmatch(r"/api/projects/([\w-]+)", path)
            if m:
                p = load_proj(m.group(1))
                if not p:
                    return self.err("项目不存在", 404)
                for k in ("name", "client", "platform"):
                    if k in body:
                        p[k] = body[k]
                if "answers" in body:
                    p["answers"] = body["answers"]
                if "features" in body:
                    p["features"] = body["features"]
                if "feedback" in body:
                    p["feedback"] = body["feedback"]
                save_proj(p)
                return self.send_json({"project": p, "completeness": engine.completeness(p),
                                       "followups": engine.active_followups(p)})
            return self.err("Not Found", 404)
        except Exception as e:
            return self.err(f"服务异常：{e}", 500)

    def do_DELETE(self):
        path = unquote(urlparse(self.path).path)
        m = re.fullmatch(r"/api/projects/([\w-]+)", path)
        if m:
            fp = proj_path(m.group(1))
            if fp and os.path.exists(fp):
                os.remove(fp)
            return self.send_json({"ok": True})
        return self.err("Not Found", 404)

    # ---- business ----
    def extract(self, pid, body):
        p = load_proj(pid)
        if not p:
            return self.err("项目不存在", 404)
        transcript = body.get("transcript", "")
        if len(transcript.strip()) < 20:
            return self.err("纪要内容太短")
        mode = "rules"
        drafts = {}
        if llm_available():
            try:
                qs = []
                for d in engine.QUESTION_BANK:
                    for q in d["questions"]:
                        qs.append({"id": q["id"], "q": q["text"]})
                prompt = ("你是资深产品经理。下面是一份客户访谈纪要和一组结构化问题。"
                          "请从纪要中抽取每个问题的答案，只输出 JSON 对象 {问题id: 答案文本}。"
                          "纪要中没有依据的问题不要编造，直接省略该 id。答案用中文、忠实原文信息。\n\n"
                          f"问题列表：{json.dumps(qs, ensure_ascii=False)}\n\n访谈纪要：\n{transcript[:12000]}")
                out = strip_fence(llm_chat([{"role": "user", "content": prompt}], max_tokens=4000))
                drafts = json.loads(out)
                mode = "llm"
            except Exception:
                drafts = {}
        if not drafts:
            drafts = engine.extract_from_transcript(p, transcript)
            mode = "rules"
        added = 0
        for qid, text in drafts.items():
            if qid in engine.Q_INDEX and text and not (p["answers"].get(qid) or {}).get("text"):
                p["answers"][qid] = {"text": str(text)[:2000], "status": "draft"}
                added += 1
        save_proj(p)
        return self.send_json({"project": p, "mode": mode, "added": added,
                               "completeness": engine.completeness(p),
                               "followups": engine.active_followups(p)})

    def synthesize(self, pid):
        p = load_proj(pid)
        if not p:
            return self.err("项目不存在", 404)
        if not (p["answers"].get("c1") or {}).get("text"):
            return self.err("请先回答「期望能力 c1」：客户希望工具具备哪些能力（一行一条）")
        features, out_scope = engine.synthesize(p)
        # 保留手动编辑过但不在最新拆解里的功能
        names = {f["name"] for f in features}
        for f in p.get("features", []):
            if f["name"] not in names:
                features.append(f)
        p["features"] = features
        p["out_scope"] = out_scope
        p["prd_md"] = engine.build_prd(p, features, out_scope)
        p["prd_at"] = time.strftime("%Y-%m-%d %H:%M")
        save_proj(p)
        return self.send_json({"project": p, "completeness": engine.completeness(p)})

    def generate(self, pid, body):
        p = load_proj(pid)
        if not p:
            return self.err("项目不存在", 404)
        comp = engine.completeness(p)
        if not comp["gate_ok"]:
            return self.err("信息不足：至少需要回答「目标用户 u1」和「期望能力 c1」才能生成 demo")
        if not p.get("features"):
            features, out_scope = engine.synthesize(p)
            p["features"], p["out_scope"] = features, out_scope
            p["prd_md"] = engine.build_prd(p, features, out_scope)
        note_req = body.get("note", "")
        mode, note = "rules", ""
        html_text = None
        if llm_available() and body.get("use_llm", True):
            try:
                plat = "移动端 App（页面放在居中的手机外壳内，底部 Tab 导航）" if p.get("platform") == "mobile" else "Web 管理后台（左侧导航布局）"
                prompt = (
                    "你是资深产品设计师兼前端工程师。根据下面的 PRD，产出一个给需求方演示用的**单文件可点击高保真 HTML 原型**。\n"
                    "硬性要求：\n"
                    "1. 只输出完整 HTML（<!DOCTYPE html> 开头），内联全部 CSS/JS，不引用任何外部资源/CDN/图片链接。\n"
                    f"2. 形态：{plat}。界面全中文，视觉现代专业（浅色、圆角卡片、主色 #4f46e5）。\n"
                    "3. 覆盖 PRD 中 Must/Should 功能对应的页面，页面间通过 JS 切换（不刷新），核心流程必须可点击走通：列表→详情、新建表单→提交提示→返回列表。\n"
                    "4. 使用与行业匹配的真实感假数据（8 行以上），标注「演示数据」。空态/提交成功要有反馈提示。\n"
                    "5. PRD 中的「demo 高光验证点」对应的页面要重点打磨。\n"
                    f"6. 本次迭代要求：{note_req or '首版'}\n\n"
                    f"PRD：\n{p.get('prd_md', '')[:14000]}")
                out = strip_fence(llm_chat([{"role": "user", "content": prompt}], max_tokens=16000, temperature=0.5))
                if "<html" in out.lower() and "</html>" in out.lower():
                    html_text = out
                    mode, note = "llm", "大模型生成（OpenAI 兼容接口）。"
            except Exception as e:
                note = f"大模型调用失败（{e}），已回退规则模板。"
        if html_text is None:
            html_text, gen_note = demo.generate_demo(p, p["features"])
            note = note or gen_note
        n = len(p["versions"]) + 1
        vdir = os.path.join(VER_DIR, pid)
        os.makedirs(vdir, exist_ok=True)
        with open(os.path.join(vdir, f"v{n}.html"), "w", encoding="utf-8") as f:
            f.write(html_text)
        p["versions"].append({"n": n, "mode": mode, "note": note, "iteration": note_req,
                              "created_at": time.strftime("%Y-%m-%d %H:%M"),
                              "score": comp["score"]})
        save_proj(p)
        return self.send_json({"project": p, "version": n})

    # ---- static ----
    def serve_static(self, rel):
        rel = rel.lstrip("/")
        fp = os.path.normpath(os.path.join(STATIC, rel))
        if not fp.startswith(STATIC) or not os.path.isfile(fp):
            return self.err("Not Found", 404)
        ctype = {"html": "text/html", "js": "application/javascript", "css": "text/css",
                 "svg": "image/svg+xml", "png": "image/png"}.get(fp.rsplit(".", 1)[-1], "application/octet-stream")
        with open(fp, "rb") as f:
            body = f.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    seed_sample()
    print(f"PM Demo Studio 已启动 →  http://localhost:{PORT}")
    print(f"数据目录：{DATA}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()