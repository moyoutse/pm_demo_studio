# -*- coding: utf-8 -*-
"""PM 知识引擎：结构化访谈问题库、完备度评估、需求合成、PRD 生成。"""
import re
import time

# ---------------- 结构化访谈问题库 ----------------
# 每个维度带权重；required 问题计入完备度闸门；followups 为条件追问。
QUESTION_BANK = [
    {
        "id": "bg", "name": "业务背景", "weight": 10,
        "questions": [
            {"id": "b1", "text": "客户/业务方是谁？属于什么行业、什么规模？", "required": True,
             "hint": "行业决定 demo 的假数据和术语，尽量具体，如：华东地区连锁口腔诊所，30 家门店",
             "kw": ["公司", "行业", "客户", "集团", "门店", "医院", "学校", "工厂", "平台"]},
            {"id": "b2", "text": "为什么是现在做这件事？触发因素是什么？", "required": False,
             "hint": "新政策 / 业务扩张 / 老系统撑不住 / 老板拍脑袋？触发因素决定优先级判断",
             "kw": ["因为", "由于", "政策", "扩张", "替换", "升级", "老板"]},
            {"id": "b3", "text": "这个项目要达成的业务目标是什么？尽量量化。", "required": True,
             "hint": "例：对账人力从 3 人天/周降到 0.5；线索转化率提升 20%",
             "kw": ["目标", "提升", "降低", "减少", "节省", "效率", "转化"]},
        ],
    },
    {
        "id": "user", "name": "用户与角色", "weight": 15,
        "questions": [
            {"id": "u1", "text": "最终使用者是谁？有哪几类角色？", "required": True,
             "hint": "列出角色即可，如：门店店长、区域经理、总部运营",
             "kw": ["角色", "店长", "经理", "运营", "管理员", "员工", "老师", "医生", "销售"]},
            {"id": "u2", "text": "各角色的使用频率和技术熟练度如何？", "required": False,
             "hint": "高频低熟练度 → 界面要极简；低频 → 要防遗忘设计",
             "kw": ["每天", "每周", "偶尔", "熟练", "不会", "年纪"]},
            {"id": "u3", "text": "谁拍板验收？谁是关键决策人？", "required": False,
             "hint": "demo 首先是给决策人看的，验证点要对准他关心的事",
             "kw": ["拍板", "验收", "决策", "老板", "总监", "负责人"]},
        ],
    },
    {
        "id": "scene", "name": "场景与痛点", "weight": 20,
        "questions": [
            {"id": "s1", "text": "描述 1-3 个最典型的使用场景：谁、在什么时候、做什么。", "required": True,
             "hint": "写成一句话故事：每周一早上，区域经理要汇总上周各店业绩报给总部",
             "kw": ["场景", "每天", "每周", "早上", "月底", "汇总", "现场"]},
            {"id": "s2", "text": "现在没有这个工具时，他们是怎么解决的？", "required": False,
             "hint": "现状替代方案 = 你的真正竞品",
             "kw": ["excel", "表格", "微信", "纸质", "人工", "手工", "邮件", "口头"],
             "followups": [
                 {"trigger": ["excel", "表格", "手工", "人工"],
                  "text": "追问：现在这套人工/表格方式，每次大概花多长时间？涉及多少数据量？最容易出错在哪一步？"}]},
            {"id": "s3", "text": "现状最痛的点是什么？发生频率和代价多大？", "required": True,
             "hint": "痛点要能换算成钱或时间，否则优先级站不住",
             "kw": ["痛", "麻烦", "出错", "漏", "慢", "加班", "投诉", "丢"]},
        ],
    },
    {
        "id": "cap", "name": "期望能力", "weight": 25,
        "questions": [
            {"id": "c1", "text": "希望工具具备哪些能力？请逐条列出（一行一条）。", "required": True,
             "hint": "一行一条，如：\n客户档案管理\n跟进记录\n业绩看板\n审批流程",
             "kw": ["希望", "需要", "功能", "支持", "能够", "可以"],
             "followups": [
                 {"trigger": ["报表", "统计", "看板", "分析", "汇总"],
                  "text": "追问：报表看哪些维度？多久看一次？给谁看？看完之后要做什么决策？"},
                 {"trigger": ["审批", "流程", "审核"],
                  "text": "追问：流程有几个节点？每个节点谁来审？驳回后回到哪一步？有没有超时规则？"},
                 {"trigger": ["导入", "对接", "集成", "同步", "接口"],
                  "text": "追问：对接哪个系统？数据格式是什么？单向还是双向？多久同步一次？"},
                 {"trigger": ["通知", "提醒", "推送", "消息"],
                  "text": "追问：什么事件触发通知？通知谁？通过什么渠道（站内/短信/企微）？"}]},
            {"id": "c2", "text": "其中哪一条是「没有它这次就不算成功」的？", "required": True,
             "hint": "这是 demo 必须重点走通的核心流程，只能选 1-2 条",
             "kw": ["核心", "最重要", "必须", "关键", "成功"]},
            {"id": "c3", "text": "有没有明确不做、或以后再说的内容？", "required": False,
             "hint": "范围外清单和范围同样重要，写进 PRD 防止扯皮",
             "kw": ["不做", "以后", "二期", "暂不", "不需要"]},
        ],
    },
    {
        "id": "data", "name": "数据与规则", "weight": 10,
        "questions": [
            {"id": "d1", "text": "涉及哪些核心数据对象？关键字段有哪些？", "required": False,
             "hint": "如：客户（姓名/电话/来源/等级）、订单（金额/状态/门店）",
             "kw": ["字段", "数据", "档案", "订单", "客户", "记录"]},
            {"id": "d2", "text": "有没有权限和可见性要求？", "required": False,
             "hint": "谁能看全部？谁只能看自己的？有没有敏感字段？",
             "kw": ["权限", "可见", "只能", "保密", "敏感"]},
            {"id": "d3", "text": "数据从哪里来：手工录入、批量导入，还是系统对接？", "required": False,
             "hint": "决定 demo 里要不要做导入/对接入口",
             "kw": ["录入", "导入", "对接", "同步"]},
        ],
    },
    {
        "id": "metric", "name": "成功标准", "weight": 10,
        "questions": [
            {"id": "m1", "text": "上线后用什么指标判断这件事做成了？", "required": False,
             "hint": "和 b3 的业务目标呼应，但要可测量",
             "kw": ["指标", "衡量", "判断", "标准"]},
            {"id": "m2", "text": "需求方看 demo 时，最希望被验证/被打动的点是什么？", "required": True,
             "hint": "这决定 demo 的「高光页面」，生成时会重点打磨",
             "kw": ["验证", "打动", "亮点", "演示", "汇报"]},
        ],
    },
    {
        "id": "cons", "name": "约束条件", "weight": 5,
        "questions": [
            {"id": "k1", "text": "时间要求和关键里程碑？", "required": False, "hint": "什么时候要给谁看什么", "kw": ["月", "周", " deadline", "上线", "汇报"]},
            {"id": "k2", "text": "技术、合规、部署上有什么硬约束？", "required": False, "hint": "如：必须私有化部署 / 数据不能出内网 / 只能用企微", "kw": ["私有化", "内网", "合规", "等保", "信创"]},
            {"id": "k3", "text": "预算或资源约束？", "required": False, "hint": "影响 MVP 裁剪的激进程度", "kw": ["预算", "人力", "成本", "万"]},
        ],
    },
    {
        "id": "form", "name": "形态偏好", "weight": 5,
        "questions": [
            {"id": "f1", "text": "产品形态以 Web 还是移动端为主？", "required": False, "hint": "在项目设置里也可以直接切换", "kw": ["web", "网页", "后台", "手机", "app", "小程序", "移动"]},
            {"id": "f2", "text": "有没有参考产品或风格偏好？", "required": False, "hint": "如：像飞书那样简洁 / 像某某竞品", "kw": ["像", "参考", "风格", "简洁", "竞品"]},
        ],
    },
]

Q_INDEX = {}
for _d in QUESTION_BANK:
    for _q in _d["questions"]:
        Q_INDEX[_q["id"]] = (_d, _q)


def bank_public():
    return QUESTION_BANK


def _ans(project, qid):
    a = project.get("answers", {}).get(qid)
    if isinstance(a, dict):
        return (a.get("text") or "").strip()
    return ""


def completeness(project):
    """按维度加权计算信息完备度，并给出闸门判断。"""
    dims = []
    total_w = 0
    got_w = 0.0
    missing_required = []
    for d in QUESTION_BANK:
        qs = d["questions"]
        req = [q for q in qs if q.get("required")]
        answered = sum(1 for q in qs if _ans(project, q["id"]))
        req_answered = sum(1 for q in req if _ans(project, q["id"]))
        ratio = (0.6 * (req_answered / len(req)) if req else 0.6) + 0.4 * (answered / len(qs))
        total_w += d["weight"]
        got_w += d["weight"] * ratio
        for q in req:
            if not _ans(project, q["id"]):
                missing_required.append({"dim": d["name"], "qid": q["id"], "text": q["text"]})
        dims.append({"id": d["id"], "name": d["name"], "weight": d["weight"],
                     "answered": answered, "total": len(qs),
                     "required_missing": len(req) - req_answered,
                     "percent": round(ratio * 100)})
    score = round(got_w / total_w * 100)
    # 闸门：期望能力 + 目标用户 必须有答案，否则不允许生成 demo
    gate_ok = bool(_ans(project, "c1") and _ans(project, "u1"))
    if score >= 75:
        level, advice = "充分", "信息充分，可以生成高质量 demo。"
    elif score >= 50:
        level, advice = "基本可用", "可以生成 demo，但建议补齐标红的必答项，减少跑偏。"
    else:
        level, advice = "不足", "信息不足，建议继续访谈；强行生成的 demo 很可能跑偏。"
    return {"score": score, "level": level, "advice": advice,
            "gate_ok": gate_ok, "dims": dims, "missing_required": missing_required}


def active_followups(project):
    """根据已有答案中的触发词，返回应展示的追问。"""
    out = []
    for d in QUESTION_BANK:
        for q in d["questions"]:
            text = _ans(project, q["id"]).lower()
            if not text:
                continue
            for i, fu in enumerate(q.get("followups", [])):
                if any(t.lower() in text for t in fu["trigger"]):
                    out.append({"id": f'{q["id"]}_fu{i}', "parent": q["id"],
                                "dim": d["id"], "text": fu["text"]})
    return out


def extract_from_transcript(project, transcript):
    """本地规则模式：从访谈纪要中按关键词抽取候选答案（草稿，需人工确认）。"""
    sentences = [s.strip() for s in re.split(r"[。！？!?\n；;]", transcript) if len(s.strip()) >= 6]
    drafts = {}
    for d in QUESTION_BANK:
        for q in d["questions"]:
            hits = [s for s in sentences if any(k.lower() in s.lower() for k in q.get("kw", []))]
            if hits and not _ans(project, q["id"]):
                drafts[q["id"]] = "；".join(hits[:3])[:500]
    return drafts


# ---------------- 需求合成 ----------------
TYPE_RULES = [
    ("dashboard", ["看板", "统计", "报表", "分析", "汇总", "驾驶舱", "大屏", "概览"]),
    ("form", ["新增", "录入", "申请", "提交", "创建", "登记", "发起", "填报"]),
    ("detail", ["详情", "查看", "档案", "画像"]),
    ("list", ["管理", "列表", "查询", "记录", "台账", "清单", "审批", "流程", "跟进"]),
]


def infer_type(name):
    for t, kws in TYPE_RULES:
        if any(k in name for k in kws):
            return t
    return "list"


def split_capabilities(text):
    items = []
    for line in re.split(r"[\n；;]", text):
        line = re.sub(r"^\s*(\d+[\.、\)]|[（(]\d+[）)]|[-•*])\s*", "", line.strip())
        if not line:
            continue
        parts = [p.strip() for p in line.split("、") if p.strip()]
        items.extend(parts if len(parts) > 1 else [line])
    seen, out = set(), []
    for it in items:
        if 2 <= len(it) <= 30 and it not in seen:
            seen.add(it)
            out.append(it)
    return out[:10]


def synthesize(project):
    """访谈答案 → 功能清单（用户故事 + MoSCoW）。已有手动编辑的功能则保留其优先级/类型。"""
    caps = split_capabilities(_ans(project, "c1"))
    core = _ans(project, "c2")
    role = _ans(project, "u1")
    role_short = re.split(r"[、，,。\s]", role)[0][:12] or "用户"
    benefit = _ans(project, "s3") or _ans(project, "b3") or "提升工作效率"
    benefit_short = re.split(r"[。；;！!]", benefit)[0][:40]
    old = {f["name"]: f for f in project.get("features", [])}
    features = []
    for i, name in enumerate(caps):
        prev = old.get(name, {})
        must = (name in core) or (core and core in name) or i == 0
        prio = prev.get("priority") or ("must" if must else ("should" if i < 4 else "could"))
        features.append({
            "id": prev.get("id") or f"F{i+1}",
            "name": name,
            "type": prev.get("type") or infer_type(name),
            "priority": prio,
            "story": f"作为{role_short}，我希望「{name}」，以便{benefit_short}。",
            "note": prev.get("note", ""),
        })
    out_scope = split_capabilities(_ans(project, "c3"))
    return features, out_scope


EDGE_CHECKLIST = [
    "空态：首次使用没有任何数据时，页面显示什么？引导做什么？",
    "错误态：提交失败 / 网络异常时，用户看到什么？数据会丢吗？",
    "权限：不同角色看到的数据范围和操作按钮是否一致？越权访问如何处理？",
    "极端数据：0 条 / 1 万条记录、超长文本、特殊字符时页面是否正常？",
    "并发与冲突：两个人同时改同一条记录，以谁为准？",
    "流程回退：审批驳回 / 撤销后，数据回到哪个状态？",
    "通知触达：关键事件没被看到怎么办？是否需要提醒兜底？",
]

INVEST_HINTS = [
    "I 独立：每条功能尽量能独立交付演示，避免互相卡死。",
    "N 可协商：功能描述写「要解决的问题」而非「实现方式」，给方案留空间。",
    "V 有价值：每条用户故事都要能回答「所以呢？」——对应用户价值。",
    "E 可估算：描述含糊到无法估工作量的条目，需要继续拆访谈。",
    "S 小：一条功能超过两周工作量就该拆。",
    "T 可测试：每条故事应有可验收的判定条件（demo 走通即是一种验收）。",
]


def build_prd(project, features, out_scope):
    a = lambda qid: _ans(project, qid) or "（待补充）"
    comp = completeness(project)
    prio_cn = {"must": "Must（必须）", "should": "Should（应该）", "could": "Could（可以）", "wont": "Won't（暂不）"}
    type_cn = {"dashboard": "看板/统计", "list": "列表/管理", "form": "表单/流程", "detail": "详情/档案"}
    lines = []
    lines.append(f"# {project.get('name', '未命名项目')} — 需求说明（PRD）\n")
    lines.append(f"> 客户：{project.get('client') or '—'} ｜ 形态：{'移动端' if project.get('platform')=='mobile' else 'Web 端'} ｜ "
                 f"生成时间：{time.strftime('%Y-%m-%d %H:%M')} ｜ 访谈完备度：{comp['score']}%（{comp['level']}）\n")
    lines.append("## 1. 背景与目标\n")
    lines.append(f"- **客户与行业**：{a('b1')}")
    lines.append(f"- **触发因素**：{a('b2')}")
    lines.append(f"- **业务目标**：{a('b3')}\n")
    lines.append("## 2. 用户与角色\n")
    lines.append(f"- **角色**：{a('u1')}")
    lines.append(f"- **使用频率/熟练度**：{a('u2')}")
    lines.append(f"- **决策人**：{a('u3')}\n")
    lines.append("## 3. 场景与痛点\n")
    lines.append(f"- **典型场景**：{a('s1')}")
    lines.append(f"- **现状替代方案**：{a('s2')}")
    lines.append(f"- **核心痛点**：{a('s3')}\n")
    lines.append("## 4. 功能需求（用户故事 + MoSCoW）\n")
    lines.append("| 编号 | 功能 | 类型 | 优先级 | 用户故事 |")
    lines.append("| --- | --- | --- | --- | --- |")
    for f in features:
        lines.append(f"| {f['id']} | {f['name']} | {type_cn.get(f['type'], f['type'])} | {prio_cn.get(f['priority'], f['priority'])} | {f['story']} |")
    lines.append("")
    core = _ans(project, "c2")
    if core:
        lines.append(f"**核心验证流程（demo 必须走通）**：{core}\n")
    lines.append("## 5. 数据与规则\n")
    lines.append(f"- **核心数据对象**：{a('d1')}")
    lines.append(f"- **权限要求**：{a('d2')}")
    lines.append(f"- **数据来源**：{a('d3')}\n")
    lines.append("## 6. 边界与异常检查清单\n")
    for c in EDGE_CHECKLIST:
        lines.append(f"- [ ] {c}")
    lines.append("")
    lines.append("## 7. 成功标准\n")
    lines.append(f"- **上线指标**：{a('m1')}")
    lines.append(f"- **demo 高光验证点**：{a('m2')}\n")
    lines.append("## 8. 约束\n")
    lines.append(f"- 时间：{a('k1')}\n- 技术/合规：{a('k2')}\n- 预算/资源：{a('k3')}\n")
    lines.append("## 9. 范围外（本期不做）\n")
    if out_scope:
        for o in out_scope:
            lines.append(f"- {o}")
    else:
        lines.append("- （访谈中未明确，建议与需求方确认）")
    lines.append("")
    lines.append("## 附：故事质量自检（INVEST）\n")
    for h in INVEST_HINTS:
        lines.append(f"- {h}")
    return "\n".join(lines)