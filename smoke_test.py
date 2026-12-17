# -*- coding: utf-8 -*-
"""端到端冒烟测试：访谈→合成→生成 Web/移动端 demo→反馈迭代。"""
import json
import urllib.request

BASE = "http://localhost:8765"


def call(path, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


projects = call("/api/projects")["projects"]
pid = projects[0]["id"]
call(f"/api/projects/{pid}", "PUT", {"platform": "web"})

answers = {
    "b1": {"text": "康齿口腔连锁，华东地区 30 家门店的口腔诊所集团", "status": "confirmed"},
    "b3": {"text": "客户复诊率从 40% 提升到 60%，前台每天电话回访时间减少 2 小时", "status": "confirmed"},
    "u1": {"text": "门店前台、店长、总部运营三类角色", "status": "confirmed"},
    "s1": {"text": "每天早上前台查看当天预约和待回访客户；每周一店长看门店业绩汇总", "status": "confirmed"},
    "s2": {"text": "现在用 excel 表格加微信群人工跟进，经常漏回访", "status": "confirmed"},
    "s3": {"text": "最痛的是漏回访导致客户流失，每月约损失 5 万营收", "status": "confirmed"},
    "c1": {"text": "客户档案管理\n回访任务管理\n门店业绩看板\n回访记录提交", "status": "confirmed"},
    "c2": {"text": "回访任务管理是核心，没有它就不算成功", "status": "confirmed"},
    "c3": {"text": "在线支付、库存管理暂不做", "status": "confirmed"},
    "m2": {"text": "让老板一眼看到今天谁该回访、漏了哪些", "status": "confirmed"},
}
d = call(f"/api/projects/{pid}", "PUT", {"answers": answers})
comp = d["completeness"]
print("完备度:", comp["score"], comp["level"], "gate:", comp["gate_ok"])
print("触发追问:", [f["text"][:30] for f in d["followups"]])
assert comp["gate_ok"]

d = call(f"/api/projects/{pid}/synthesize", "POST")
p = d["project"]
print("功能:", [(f["name"], f["type"], f["priority"]) for f in p["features"]])
print("范围外:", p["out_scope"])
assert p["prd_md"] and "用户故事" in p["prd_md"]

d = call(f"/api/projects/{pid}/generate", "POST", {"note": ""})
v = d["version"]
print("Web demo v", v, "note:", d["project"]["versions"][-1]["note"])
with urllib.request.urlopen(f"{BASE}/preview/{pid}/{v}") as r:
    html = r.read().decode()
assert "<html" in html and "openDetail" in html and '<div class="layout">' in html
print("Web HTML 长度:", len(html))

# 移动端
call(f"/api/projects/{pid}", "PUT", {"platform": "mobile"})
d = call(f"/api/projects/{pid}/generate", "POST", {"note": "移动端版本"})
v2 = d["version"]
with urllib.request.urlopen(f"{BASE}/preview/{pid}/{v2}") as r:
    html2 = r.read().decode()
assert '<body class="mob">' in html2 and 'class="tabbar"' in html2
print("Mobile HTML 长度:", len(html2))

# Web（最后生成，保持示例项目最新版本为 Web）
call(f"/api/projects/{pid}", "PUT", {"platform": "web"})
d = call(f"/api/projects/{pid}/generate", "POST", {"note": "Web 版本"})
v3 = d["version"]
with urllib.request.urlopen(f"{BASE}/preview/{pid}/{v3}") as r:
    html3 = r.read().decode()
assert '<div class="layout">' in html3 and 'id="p-home"' in html3
print("Web(最终) HTML 长度:", len(html3))

# 反馈迭代
call(f"/api/projects/{pid}/feedback", "POST", {"text": "老板希望看板突出漏回访数量"})
d = call(f"/api/projects/{pid}", "GET")
print("反馈数:", len(d["project"]["feedback"]), "版本数:", len(d["project"]["versions"]))

# 纪要抽取（规则模式）
d = call(f"/api/projects/{pid}/extract", "POST", {"transcript": "客户是华东的康齿口腔连锁集团，一共三十家门店。他们希望提升复诊率，降低前台回访的人力成本。现在门店前台每天用excel表格人工整理回访名单。角色包括店长和总部运营。"})
print("抽取 mode:", d["mode"], "added:", d["added"])
print("ALL PASS")