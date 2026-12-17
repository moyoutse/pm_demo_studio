# -*- coding: utf-8 -*-
"""规则模板 Demo 生成器：PRD/功能清单 → 单文件可点击 HTML 原型（Web / 移动端）。"""
import html as H
import random
import time

STATUS = [("进行中", "blue"), ("已完成", "green"), ("待处理", "orange"), ("已驳回", "red")]
OWNERS = ["张伟", "李娜", "王强", "赵敏", "陈杰", "刘洋"]

INDUSTRY_PACKS = [
    (["口腔", "医疗", "医院", "诊所", "健康"], "患者", ["复诊预约", "初诊建档", "洁牙套餐", "正畸咨询", "术后回访", "种植牙评估"]),
    (["教育", "学校", "培训", "课程", "学员"], "学员", ["秋季班报名", "续费跟进", "试听课安排", "课耗核对", "退费申请", "转班申请"]),
    (["电商", "零售", "门店", "商城", "订单"], "订单", ["双十一大促单", "会员复购单", "门店自提单", "退换货单", "团购批发单", "新品首购单"]),
    (["物流", "仓", "供应链", "运输"], "运单", ["华东干线班次", "冷链专线单", "同城配送单", "入库预约单", "异常件处理", "对账单生成"]),
    (["金融", "银行", "保险", "信贷", "理财"], "客户", ["开户申请", "授信审批", "保单续期", "风险回访", "额度调整", "理赔受理"]),
    (["制造", "工厂", "生产", "设备"], "工单", ["A线巡检工单", "设备保养单", "备件领用单", "质检异常单", "排产变更单", "停机报备单"]),
]


def industry_pack(project):
    text = " ".join(str(v.get("text", "")) for v in project.get("answers", {}).values() if isinstance(v, dict))
    text += project.get("name", "") + project.get("client", "")
    for kws, entity, names in INDUSTRY_PACKS:
        if any(k in text for k in kws):
            return entity, names
    return "记录", ["业务事项 A", "业务事项 B", "业务事项 C", "业务事项 D", "业务事项 E", "业务事项 F"]


def esc(s):
    return H.escape(str(s))


def rows_for(project, entity, n=8):
    rnd = random.Random(project.get("id", "x"))
    _, names = industry_pack(project)
    rows = []
    for i in range(n):
        st, color = rnd.choice(STATUS)
        rows.append({
            "code": f"{entity[:1].upper() if entity[0].isascii() else 'NO'}-{2026000 + i * 7 + rnd.randint(1, 6)}",
            "name": rnd.choice(names) + f" #{i + 1}",
            "owner": rnd.choice(OWNERS),
            "status": st, "color": color,
            "date": f"2026-12-{rnd.randint(1, 17):02d}",
            "amount": f"¥{rnd.randint(2, 98) * 100:,}",
        })
    return rows


CSS = """
*{margin:0;padding:0;box-sizing:border-box;font-family:-apple-system,'PingFang SC','Microsoft YaHei',sans-serif}
body{background:#f3f4f6;color:#111827;font-size:14px}
.layout{display:flex;min-height:100vh}
.side{width:220px;background:#111827;color:#d1d5db;position:fixed;top:0;bottom:0;display:flex;flex-direction:column}
.logo{padding:20px 18px;font-size:16px;font-weight:700;color:#fff;border-bottom:1px solid #1f2937}
.logo small{display:block;font-weight:400;font-size:11px;color:#6b7280;margin-top:4px}
.nav{flex:1;padding:12px 8px;overflow:auto}
.nav a{display:flex;align-items:center;gap:8px;padding:10px 12px;border-radius:8px;color:#9ca3af;text-decoration:none;cursor:pointer;margin-bottom:2px}
.nav a:hover{background:#1f2937;color:#fff}
.nav a.on{background:#4f46e5;color:#fff}
.side .foot{padding:14px 18px;font-size:11px;color:#4b5563;border-top:1px solid #1f2937}
.main{flex:1;margin-left:220px;display:flex;flex-direction:column;min-height:100vh}
.top{height:56px;background:#fff;border-bottom:1px solid #e5e7eb;display:flex;align-items:center;padding:0 24px;gap:16px;position:sticky;top:0;z-index:5}
.top h2{font-size:16px}
.top .sp{flex:1}
.avatar{width:32px;height:32px;border-radius:50%;background:#4f46e5;color:#fff;display:flex;align-items:center;justify-content:center;font-size:13px}
.content{padding:24px;max-width:1200px;width:100%;margin:0 auto}
.page{display:none}.page.on{display:block}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:20px}
.card{background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:18px}
.card .k{font-size:12px;color:#6b7280}.card .v{font-size:26px;font-weight:700;margin:6px 0}
.card .d{font-size:12px}.up{color:#059669}.down{color:#dc2626}
.panel{background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:20px;margin-bottom:20px}
.panel h3{font-size:15px;margin-bottom:14px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:20px}
table{width:100%;border-collapse:collapse}
th{text-align:left;font-size:12px;color:#6b7280;font-weight:500;padding:10px 12px;border-bottom:1px solid #e5e7eb;background:#f9fafb}
td{padding:12px;border-bottom:1px solid #f3f4f6}
tbody tr{cursor:pointer}tbody tr:hover{background:#f9fafb}
.badge{display:inline-block;padding:3px 10px;border-radius:99px;font-size:12px}
.badge.blue{background:#dbeafe;color:#1d4ed8}.badge.green{background:#d1fae5;color:#047857}
.badge.orange{background:#fef3c7;color:#b45309}.badge.red{background:#fee2e2;color:#b91c1c}
.btn{display:inline-flex;align-items:center;gap:6px;padding:8px 16px;border-radius:8px;border:1px solid #e5e7eb;background:#fff;cursor:pointer;font-size:13px}
.btn.pri{background:#4f46e5;border-color:#4f46e5;color:#fff}
.btn:hover{opacity:.88}
.toolbar{display:flex;gap:10px;margin-bottom:16px;align-items:center}
.toolbar input,.toolbar select{padding:8px 12px;border:1px solid #e5e7eb;border-radius:8px;font-size:13px;background:#fff}
.toolbar input{width:240px}
.toolbar .sp{flex:1}
.form-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.field label{display:block;font-size:13px;color:#374151;margin-bottom:6px}
.field label b{color:#dc2626}
.field input,.field select,.field textarea{width:100%;padding:9px 12px;border:1px solid #d1d5db;border-radius:8px;font-size:13px}
.field textarea{min-height:88px;resize:vertical}
.field.full{grid-column:1/-1}
.desc{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:8px}
.desc .it .k{font-size:12px;color:#6b7280}.desc .it .v{margin-top:4px;font-weight:500}
.timeline{border-left:2px solid #e5e7eb;margin-left:6px;padding-left:18px}
.timeline .ev{position:relative;padding-bottom:18px}
.timeline .ev:before{content:'';position:absolute;left:-24px;top:4px;width:10px;height:10px;border-radius:50%;background:#4f46e5}
.timeline .t{font-size:12px;color:#9ca3af}
.bars{display:flex;align-items:flex-end;gap:14px;height:140px;padding-top:10px}
.bars .b{flex:1;background:linear-gradient(180deg,#818cf8,#4f46e5);border-radius:6px 6px 0 0;position:relative}
.bars .b span{position:absolute;bottom:-22px;left:0;right:0;text-align:center;font-size:11px;color:#6b7280}
.toast{position:fixed;top:70px;left:50%;transform:translateX(-50%);background:#111827;color:#fff;padding:10px 22px;border-radius:8px;font-size:13px;opacity:0;transition:.3s;z-index:99;pointer-events:none}
.toast.show{opacity:1}
.note{background:#eef2ff;border:1px solid #c7d2fe;color:#3730a3;padding:10px 14px;border-radius:8px;font-size:12px;margin-bottom:16px}
.empty{text-align:center;color:#9ca3af;padding:40px 0}
/* ------- mobile ------- */
body.mob{background:linear-gradient(135deg,#312e81,#4f46e5);display:flex;align-items:center;justify-content:center;min-height:100vh;padding:24px}
.phone{width:390px;height:800px;background:#f3f4f6;border-radius:44px;border:10px solid #111827;overflow:hidden;position:relative;box-shadow:0 30px 80px rgba(0,0,0,.5);display:flex;flex-direction:column}
.mhead{background:#fff;padding:16px 18px 12px;display:flex;align-items:center;gap:10px;border-bottom:1px solid #e5e7eb}
.mhead .back{cursor:pointer;font-size:18px;color:#4f46e5;display:none}
.mhead h2{font-size:16px;flex:1}
.mbody{flex:1;overflow-y:auto;padding:16px}
.tabbar{display:flex;background:#fff;border-top:1px solid #e5e7eb;padding:6px 0 14px}
.tabbar a{flex:1;text-align:center;font-size:11px;color:#9ca3af;cursor:pointer;text-decoration:none}
.tabbar a .ic{font-size:20px;display:block;margin-bottom:2px}
.tabbar a.on{color:#4f46e5}
.mcard{background:#fff;border-radius:12px;padding:14px;margin-bottom:12px;cursor:pointer;border:1px solid #eee}
.mcard .r1{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}
.mcard .nm{font-weight:600}
.mcard .meta{font-size:12px;color:#6b7280}
.mstats{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:14px}
.mstats .card{padding:14px}.mstats .card .v{font-size:22px}
.quick{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:14px}
.quick a{background:#fff;border-radius:12px;padding:12px 4px;text-align:center;font-size:11px;color:#374151;cursor:pointer;text-decoration:none;border:1px solid #eee}
.quick a .ic{font-size:22px;display:block;margin-bottom:4px}
.msearch{width:100%;padding:10px 14px;border:1px solid #e5e7eb;border-radius:99px;font-size:13px;margin-bottom:12px;background:#fff}
.mfab{position:absolute;right:18px;bottom:86px;width:52px;height:52px;border-radius:50%;background:#4f46e5;color:#fff;font-size:26px;display:flex;align-items:center;justify-content:center;cursor:pointer;box-shadow:0 8px 20px rgba(79,70,229,.4)}
.mlist-item{display:flex;justify-content:space-between;padding:14px 4px;border-bottom:1px solid #f3f4f6;cursor:pointer}
.phone .form-grid{grid-template-columns:1fr}
.phone .desc{grid-template-columns:1fr 1fr}
.phone .panel{padding:14px}
.phone .toolbar{flex-wrap:wrap}
@media(max-width:900px){.cards{grid-template-columns:1fr 1fr}.grid2{grid-template-columns:1fr}.desc{grid-template-columns:1fr 1fr}}
"""

JS = """
function go(id){
  document.querySelectorAll('.page').forEach(p=>p.classList.remove('on'));
  var el=document.getElementById('p-'+id); if(el)el.classList.add('on');
  document.querySelectorAll('[data-nav]').forEach(a=>a.classList.toggle('on',a.dataset.nav===id));
  var t=document.getElementById('ptitle'); if(t&&TITLES[id])t.textContent=TITLES[id];
  var back=document.getElementById('mback');
  if(back)back.style.display=TAB_IDS.indexOf(id)>=0?'none':'block';
  var cur=document.querySelector('.page.on'); if(cur)cur.scrollTop=0;
  var mb=document.querySelector('.mbody'); if(mb)mb.scrollTop=0;
}
function toast(msg){var t=document.getElementById('toast');t.textContent=msg;t.classList.add('show');setTimeout(()=>t.classList.remove('show'),1800);}
function submitForm(listId){toast('✓ 提交成功（演示数据，不会真实保存）');setTimeout(()=>go(listId),600);}
function openDetail(code,name,status,color,owner,date,amount){
  var d=document.getElementById('detail-body');
  if(d){d.innerHTML='<div class="desc">'
   +'<div class="it"><div class="k">编号</div><div class="v">'+code+'</div></div>'
   +'<div class="it"><div class="k">状态</div><div class="v"><span class="badge '+color+'">'+status+'</span></div></div>'
   +'<div class="it"><div class="k">负责人</div><div class="v">'+owner+'</div></div>'
   +'<div class="it"><div class="k">日期</div><div class="v">'+date+'</div></div>'
   +'<div class="it"><div class="k">金额/数量</div><div class="v">'+amount+'</div></div>'
   +'<div class="it"><div class="k">来源</div><div class="v">手工录入</div></div></div>'
   +'<h3 style="margin:18px 0 12px">'+name+'</h3>';}
  go('detail');
}
function fakeSearch(inp){toast('演示原型：搜索仅作展示');}
"""

ICONS = {"dashboard": "📊", "list": "📋", "form": "✏️", "detail": "📄", "home": "🏠", "me": "👤"}


def stat_cards(rows, entity, mobile=False):
    total = len(rows) * 16
    done = sum(1 for r in rows if r["status"] == "已完成") * 16
    vals = [(f"{entity}总数", total, "+12.5%", "up"), ("本月新增", 47, "+8.2%", "up"),
            ("待处理", sum(1 for r in rows if r["status"] == "待处理") * 16, "-3.1%", "up"),
            ("完成率", f"{round(done/total*100)}%", "+5.4%", "up")]
    inner = "".join(f'<div class="card"><div class="k">{k}</div><div class="v">{v}</div><div class="d {c}">{d} 较上月</div></div>' for k, v, d, c in vals)
    return f'<div class="{"mstats" if mobile else "cards"}">{inner}</div>'


def table_html(rows, detail=True):
    trs = []
    for r in rows:
        click = (f"openDetail('{r['code']}','{esc(r['name'])}','{r['status']}','{r['color']}','{r['owner']}','{r['date']}','{r['amount']}')" if detail else "toast('演示原型')")
        trs.append(f"<tr onclick=\"{click}\"><td>{r['code']}</td><td>{esc(r['name'])}</td><td>{r['owner']}</td>"
                   f"<td><span class='badge {r['color']}'>{r['status']}</span></td><td>{r['date']}</td><td>{r['amount']}</td></tr>")
    return ("<table><thead><tr><th>编号</th><th>名称</th><th>负责人</th><th>状态</th><th>日期</th><th>金额/数量</th></tr></thead><tbody>"
            + "".join(trs) + "</tbody></table>")


def svg_line():
    pts = "0,90 60,70 120,78 180,45 240,55 300,25 360,32 420,10"
    return (f'<svg viewBox="0 0 420 110" style="width:100%;height:150px">'
            f'<polyline points="{pts}" fill="none" stroke="#4f46e5" stroke-width="3"/>'
            f'<polyline points="{pts} 420,110 0,110" fill="rgba(79,70,229,.08)" stroke="none"/></svg>')


def bars_html():
    hs = [55, 80, 40, 95, 70, 60, 88]
    days = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    return '<div class="bars" style="margin-bottom:26px">' + "".join(
        f'<div class="b" style="height:{h}%"><span>{d}</span></div>' for h, d in zip(hs, days)) + "</div>"


def page_dashboard(pid, title, rows, entity, form_id):
    return f"""<div class="page" id="p-{pid}">
<div class="note">📌 高光验证页：数据为演示用假数据，点击表格行可查看{esc(entity)}详情。</div>
{stat_cards(rows, entity)}
<div class="grid2">
<div class="panel"><h3>近 8 周趋势</h3>{svg_line()}</div>
<div class="panel"><h3>本周分布</h3>{bars_html()}</div>
</div>
<div class="panel"><h3>最新{esc(entity)} <button class="btn pri" style="float:right" onclick="go('{form_id}')">＋ 新建</button></h3>{table_html(rows[:5])}</div>
</div>"""


def page_list(pid, title, rows, entity, form_id):
    opts = "".join(f"<option>{s}</option>" for s, _ in STATUS)
    return f"""<div class="page" id="p-{pid}">
<div class="toolbar"><input placeholder="搜索{esc(entity)}名称 / 编号" onkeydown="if(event.key==='Enter')fakeSearch(this)">
<select onchange="toast('演示原型：筛选仅作展示')"><option>全部状态</option>{opts}</select>
<div class="sp"></div><button class="btn" onclick="toast('已导出（演示）')">导出</button>
<button class="btn pri" onclick="go('{form_id}')">＋ 新建{esc(entity)}</button></div>
<div class="panel" style="padding:0">{table_html(rows)}</div>
<div style="color:#6b7280;font-size:12px;text-align:right">共 {len(rows)*16} 条 · 第 1/16 页（演示分页）</div>
</div>"""


def page_form(pid, title, entity, list_id):
    return f"""<div class="page" id="p-{pid}">
<div class="panel"><h3>新建{esc(entity)}</h3>
<div class="form-grid">
<div class="field"><label><b>*</b> {esc(entity)}名称</label><input placeholder="请输入名称"></div>
<div class="field"><label><b>*</b> 类型</label><select><option>常规</option><option>加急</option><option>批量</option></select></div>
<div class="field"><label><b>*</b> 负责人</label><select>{"".join(f"<option>{o}</option>" for o in OWNERS)}</select></div>
<div class="field"><label>日期</label><input type="date" value="2026-12-17"></div>
<div class="field"><label>金额/数量</label><input placeholder="如 12000"></div>
<div class="field"><label>附件</label><input type="file"></div>
<div class="field full"><label>备注说明</label><textarea placeholder="补充背景信息、特殊要求等"></textarea></div>
</div>
<div style="margin-top:20px;display:flex;gap:10px;justify-content:flex-end">
<button class="btn" onclick="go('{list_id}')">取消</button>
<button class="btn pri" onclick="submitForm('{list_id}')">提交</button></div>
</div></div>"""


def page_detail(pid, entity, list_id, form_id):
    tl = [("创建记录", "张伟 · 12-14 09:30"), ("提交审核", "张伟 · 12-14 10:02"),
          ("审核通过", "李娜 · 12-15 14:20"), ("执行中", "系统 · 12-16 08:00")]
    evs = "".join(f'<div class="ev"><div>{t}</div><div class="t">{m}</div></div>' for t, m in tl)
    return f"""<div class="page" id="p-{pid}">
<div class="toolbar"><button class="btn" onclick="go('{list_id}')">← 返回列表</button><div class="sp"></div>
<button class="btn" onclick="toast('已发送提醒（演示）')">提醒</button>
<button class="btn pri" onclick="go('{form_id}')">编辑</button></div>
<div class="panel"><div id="detail-body"></div>
<h3 style="margin:18px 0 12px">流转记录</h3><div class="timeline">{evs}</div></div>
</div>"""


def page_me(pid):
    items = ["个人资料", "消息通知", "权限与安全", "关于本演示"]
    lis = "".join(f'<div class="mlist-item" onclick="toast(\'演示原型\')"><span>{i}</span><span style="color:#9ca3af">›</span></div>' for i in items)
    return f"""<div class="page" id="p-{pid}">
<div class="mcard" style="display:flex;gap:12px;align-items:center;cursor:default">
<div class="avatar" style="width:48px;height:48px;font-size:18px">张</div>
<div><div style="font-weight:700;font-size:16px">张伟</div><div class="meta">门店店长 · 华东一区</div></div></div>
<div class="mcard" style="cursor:default;padding:0 14px">{lis}</div></div>"""


def generate_demo(project, features):
    """返回 (html, 说明)。features 为合成后的功能清单。"""
    name = project.get("name", "产品演示")
    mobile = project.get("platform") == "mobile"
    entity, _ = industry_pack(project)
    rows = rows_for(project, entity)
    active = [f for f in features if f["priority"] in ("must", "should")][:6] or \
        [{"id": "F1", "name": f"{entity}管理", "type": "list", "priority": "must"}]

    pages, nav, titles = [], [], {}
    # 首页 / 看板
    home_type = "dashboard" if (mobile or any(f["type"] == "dashboard" for f in active)) else "dashboard"
    form_id, list_id = "form", None
    for f in active:
        pid = f["id"].lower()
        titles[pid] = f["name"]
        if f["type"] == "dashboard":
            pages.append(page_dashboard(pid, f["name"], rows, entity, form_id))
        elif f["type"] == "form":
            pages.append(page_form(pid, f["name"], entity, list_id or "home"))
        else:
            if list_id is None:
                list_id = pid
            pages.append(page_list(pid, f["name"], rows, entity, form_id))
        nav.append({"id": pid, "name": f["name"], "type": f["type"]})
    # 始终生成独立「工作台」首页，功能页保持原样
    pages.insert(0, page_dashboard("home", "工作台", rows, entity, form_id))
    nav.insert(0, {"id": "home", "name": "工作台", "type": "dashboard"})
    titles["home"] = "工作台"
    home_id = "home"
    # 通用新建表单 + 详情
    pages.append(page_form("form", f"新建{entity}", entity, list_id or home_id))
    titles["form"] = f"新建{entity}"
    pages.append(page_detail("detail", entity, list_id or home_id, "form"))
    titles["detail"] = f"{entity}详情"
    if mobile:
        pages.append(page_me("me"))
        titles["me"] = "我的"

    highlight = ""
    m2 = (project.get("answers", {}).get("m2") or {})
    if isinstance(m2, dict) and m2.get("text"):
        highlight = f'<div class="note" style="margin:0 0 16px">🎯 本次演示重点验证：{esc(m2["text"][:80])}</div>'

    tab_ids = [n["id"] for n in nav][:3] + (["me"] if mobile else [])
    js_const = ("var TITLES=" + repr_json(titles) + ";var TAB_IDS=" + repr_json(tab_ids if mobile else []) + ";"
                + f"var HOME='{home_id}';")

    if mobile:
        nav_html = "".join(f'<a data-nav="{n["id"]}" onclick="go(\'{n["id"]}\')"><span class="ic">{ICONS.get(n["type"],"📋")}</span>{esc(n["name"][:4])}</a>' for n in nav[:3])
        nav_html += f'<a data-nav="me" onclick="go(\'me\')"><span class="ic">👤</span>我的</a>'
        quick = "".join(f'<a onclick="go(\'{n["id"]}\')"><span class="ic">{ICONS.get(n["type"],"📋")}</span>{esc(n["name"][:5])}</a>' for n in nav[1:5])
        # 移动端首页：把 dashboard 页内容换成卡片流
        mrows = "".join(f'<div class="mcard" onclick="openDetail(\'{r["code"]}\',\'{esc(r["name"])}\',\'{r["status"]}\',\'{r["color"]}\',\'{r["owner"]}\',\'{r["date"]}\',\'{r["amount"]}\')">'
                        f'<div class="r1"><span class="nm">{esc(r["name"])}</span><span class="badge {r["color"]}">{r["status"]}</span></div>'
                        f'<div class="meta">{r["code"]} · {r["owner"]} · {r["date"]}</div></div>' for r in rows[:5])
        home_page = f"""<div class="page" id="p-home">
{highlight}{stat_cards(rows, entity, mobile=True)}
<div class="quick">{quick}</div>
<div style="font-weight:600;margin:4px 0 10px">最新{esc(entity)}</div>{mrows}</div>"""
        pages = [p for p in pages if 'id="p-home"' not in p]
        pages.insert(0, home_page)
        # 列表页在移动端换成卡片流
        for n in nav[1:]:
            if n["type"] in ("list", "detail"):
                cards = "".join(f'<div class="mcard" onclick="openDetail(\'{r["code"]}\',\'{esc(r["name"])}\',\'{r["status"]}\',\'{r["color"]}\',\'{r["owner"]}\',\'{r["date"]}\',\'{r["amount"]}\')">'
                                f'<div class="r1"><span class="nm">{esc(r["name"])}</span><span class="badge {r["color"]}">{r["status"]}</span></div>'
                                f'<div class="meta">{r["code"]} · {r["owner"]} · {r["date"]}</div></div>' for r in rows)
                mp = f'<div class="page" id="p-{n["id"]}"><input class="msearch" placeholder="搜索{esc(entity)}" onkeydown="if(event.key===\'Enter\')fakeSearch(this)">{cards}</div>'
                pages = [p if f'id="p-{n["id"]}"' not in p else mp for p in pages]
        body = f"""<body class="mob"><div class="phone">
<div class="mhead"><span class="back" id="mback" onclick="go(HOME)">‹</span><h2 id="ptitle">工作台</h2><div class="avatar">张</div></div>
<div class="mbody">{''.join(pages)}</div>
<div class="mfab" onclick="go('form')">＋</div>
<div class="tabbar">{nav_html}</div></div>
<div class="toast" id="toast"></div>"""
    else:
        nav_html = "".join(f'<a data-nav="{n["id"]}" onclick="go(\'{n["id"]}\')"><span>{ICONS.get(n["type"],"📋")}</span>{esc(n["name"])}</a>' for n in nav)
        body = f"""<body><div class="layout">
<div class="side"><div class="logo">{esc(name)}<small>需求验证 Demo · 假数据</small></div>
<div class="nav">{nav_html}</div><div class="foot">由 PM Demo Studio 生成<br>{time.strftime('%Y-%m-%d %H:%M')}</div></div>
<div class="main"><div class="top"><h2 id="ptitle">工作台</h2><div class="sp"></div>
<button class="btn" onclick="toast('演示原型：消息中心')">🔔</button><div class="avatar">张</div></div>
<div class="content">{highlight}{''.join(pages)}</div></div></div>
<div class="toast" id="toast"></div>"""

    doc = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(name)} · 演示原型</title><style>{CSS}</style></head>
{body}
<script>{js_const}{JS}go(HOME);</script></html>"""
    note = f"规则模板引擎生成：{len(nav)} 个导航页 + 新建表单 + 详情页，行业数据包「{entity}」。"
    return doc, note


def repr_json(obj):
    import json
    return json.dumps(obj, ensure_ascii=False)