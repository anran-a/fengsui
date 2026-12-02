# -*- coding: utf-8 -*-
"""内容 A：开篇 + 路线图（S1-S4）"""
from build_common import *

def content_a():
    S = []
    # S1 封面
    S.append(dict(kicker=None, title=None, els=[
        dict(k='p', x=0, y=0, w=PW, h=2.35, f=ACC),
        dict(k='t', x=0, y=0.5, w=PW, h=0.4, ls=[("2026 年世界职业院校技能大赛 · 总决赛", 15, "BDD4FE", True)], a='c', anim_group=1),
        dict(k='t', x=0, y=1.0, w=PW, h=0.9, ls=[("「天工开物」SOC 智能安全运营闭环平台", 38, "FFFFFF", True)], a='c', anim_group=1),
        dict(k='t', x=0, y=2.0, w=PW, h=0.4, ls=[("搭建实录 · 技术选型 · 一步步到生产", 15, "D6E2FF", False)], a='c', anim_group=1),
        dict(k='t', x=0, y=2.9, w=PW, h=0.45, ls=[("四天 · 十九个搭建步骤 · 每一步都有选型依据与生产截图", 16, ACC, True)], a='c', anim_group=2),
        dict(k='chip', x=2.17, y=3.7, w=2.2, h=0.8, t="项目经理\n统筹 · 治理 · 汇报", f=PANEL, tc=INK, s=12.5, anim_group=2),
        dict(k='chip', x=4.57, y=3.7, w=2.2, h=0.8, t="网络安全工程师\n检测 · 处置", f=PANEL, tc=INK, s=12.5, anim_group=2),
        dict(k='chip', x=6.97, y=3.7, w=2.2, h=0.8, t="运维工程师\n底座 · 部署 · 保障", f=PANEL, tc=INK, s=12.5, anim_group=2),
        dict(k='chip', x=9.37, y=3.7, w=2.2, h=0.8, t="AI应用开发工程师\n智能体研发", f=PANEL, tc=INK, s=12.5, anim_group=2),
        dict(k='t', x=0, y=4.9, w=PW, h=0.4, ls=[("参赛队伍：×××职业学院 ×××队（请替换为校名与队名）", 13, SUB, False)], a='c', anim_group=3),
        dict(k='t', x=0, y=5.3, w=PW, h=0.4, ls=[("实测基准：2026-12-01 09:21 生产环境取证 · 工单 92 张 · 监控目标全 UP", 13, SUB, False)], a='c', anim_group=3),
    ], notes="【项目经理｜00:00-01:00】开场：我们的项目是一套真实运行在内网的生产系统——四天搭建、十九个步骤、今天早上刚取的实测数据。接下来一小时按搭建时间线讲：每一步用了什么技术、为什么这么选、证据在哪。"))
    # S2 为什么做
    S.append(dict(kicker="WHY", title="为什么做这个项目：安全运营的四道坎", sub="先说痛点，再说我们怎么一步步解决", els=[
        dict(k='p', x=MX, y=1.6, w=5.95, h=1.15, f=PANEL, ln=LINE, anim_group=1),
        dict(k='t', x=MX+0.22, y=1.75, w=5.5, h=0.9, ls=[("① 告警看不过来", 15, WARN, True), ("海量告警、大量误报，没有人逐条研判", 12.5, SUB, False)], anim_group=1),
        dict(k='p', x=6.78, y=1.6, w=5.95, h=1.15, f=PANEL, ln=LINE, anim_group=1),
        dict(k='t', x=7.0, y=1.75, w=5.5, h=0.9, ls=[("② AI 结论不敢信", 15, WARN, True), ("黑盒输出、模型幻觉，甚至让模型直接拼命令", 12.5, SUB, False)], anim_group=1),
        dict(k='p', x=MX, y=2.95, w=5.95, h=1.15, f=PANEL, ln=LINE, anim_group=2),
        dict(k='t', x=MX+0.22, y=3.1, w=5.5, h=0.9, ls=[("③ 批了不敢执行", 15, WARN, True), ("高危动作直接落生产，出错没有回退", 12.5, SUB, False)], anim_group=2),
        dict(k='p', x=6.78, y=2.95, w=5.95, h=1.15, f=PANEL, ln=LINE, anim_group=2),
        dict(k='t', x=7.0, y=3.1, w=5.5, h=0.9, ls=[("④ 执行完没人知道", 15, WARN, True), ("动作无留痕、结果无回执、无法复盘", 12.5, SUB, False)], anim_group=2),
        dict(k='p', x=MX, y=4.45, w=CW, h=1.6, f=PANEL2, anim_group=3),
        dict(k='t', x=MX+0.35, y=4.68, w=CW-0.7, h=1.2,
            ls=[("我们的答案：把「处置的最后一公里」做成工程系统", 17, ACC, True),
                ("设备日志 → 归一聚合 → 工单 → AI 研判 → 人工批准 → 执行 → 回执 → 复盘", 14, INK, False),
                ("传统 SOC 只「报」不「办」——安全运营的价值不在发现，而在闭环。", 13, SUB, False)], anim_group=3),
        dict(k='t', x=MX, y=6.3, w=CW, h=0.5, ls=[("这套闭环不是设计稿：四天搭建、真实攻击验证过、今天早上还在自动处理工单。", 13.5, ACC2, True)], anim_group=4),
    ], notes="【项目经理｜01:00-02:30】先讲为什么做：四道坎——告警看不过来、AI不敢信、批了不敢执行、执行完没人知道。传统SOC只解决发现不解决办。我们的答案是把最后一公里做成工程系统，而且它不是设计稿，是真实在跑的系统。"))
    # S3 团队与边界
    rows = [["角色", "负责", "不碰", "专属技术点 / 实操"],
        ["项目经理", "目标拆解 · 治理指标 · 汇报", "代码与一切生产变更", "治理指标取数（S29）"],
        ["网络安全工程师", "检测判据 · 攻击验证 · 处置提案", "主机变更 / 生产库", "攻击重放 + 归一化源码（S24/S13）"],
        ["运维工程师", "底座 · 监控 · 部署回滚", "业务代码逻辑", "生产体检（S9）+ 部署演练（S26）"],
        ["AI应用开发工程师", "Agent 架构 · 提示词 · 动作安全", "绕过审批的任何写入", "danger_scan 实弹（S22）"]]
    S.append(dict(kicker="TEAM", title="团队与角色边界：各有领地，互为牵制", sub="人与系统里的 AI 岗位同守一条规则：提案的人不能执行，执行的人不问缘由", els=[
        dict(k='tbl', x=MX, y=1.6, cw=[2.3, 3.4, 2.9, 3.5], rows=rows, fs=12, hfs=12, rh=0.66, anim_group=1),
        dict(k='p', x=MX, y=5.35, w=CW, h=1.0, f=PANEL, ln=LINE, anim_group=2),
        dict(k='t', x=MX+0.3, y=5.52, w=CW-0.6, h=0.7,
            ls=[("镜像关系：系统里的 AI 班组（天工/开物/格物）就是这三个岗位的 AI 版——我们在管一支 AI 班组，也被这套系统训练成更规范的工程师。", 13, INK, False)]),
    ], notes="【项目经理｜02:30-04:30】讲清四个人的边界：负责什么、明确不碰什么、各自的专属技术点和现场演示在哪个时刻。这套边界系统里的AI岗位同样在守。"))
    # S4 搭建总路线
    rows2 = [["阶段", "Steps", "关键产出"],
        ["Phase 1 基础底座", "Step 01-06", "PVE · 网络/授时 · Graylog 栈 · 监控 · 安全设备 · DNS/邮件"],
        ["Phase 2 检测与闭环", "Step 07-11", "归一化 pipeline · 12 条事件定义 · 工单中枢 · 推送 · 可靠性"],
        ["Phase 3 多智能体", "Step 12-15", "三岗制 · Agent 运行时 · 提示词工程 · 动作安全"],
        ["Phase 4 验证与交付", "Step 16-19", "攻击验证与边界改造 · CMDB · 部署五步法 · .152 上线"]]
    S.append(dict(kicker="ROADMAP", title="搭建总路线：四阶段 · 十九个步骤", sub="后面按这条时间线讲，每一步都有「选了什么 · 为什么 · 证据」", els=[
        dict(k='chev', x=MX, y=1.75, w=CW, h=0.9, items=["Phase 1\n基础底座 (D1)", "Phase 2\n检测与闭环 (D1-D2)", "Phase 3\n多智能体 (D2-D3)", "Phase 4\n验证与交付 (D3-D4)"], f=ACC, tc="FFFFFF", s=12.5, anim_group=1),
        dict(k='tbl', x=MX, y=2.95, cw=[2.6, 1.9, 7.6], rows=rows2, fs=12, hfs=12, rh=0.62, anim_group=2),
        dict(k='t', x=MX, y=6.35, w=CW, h=0.4,
            ls=[("主线只有一条：每一步都要能回答「选了什么 · 为什么 · 证据在哪」。", 13.5, ACC2, True)], anim_group=3),
    ], notes="【项目经理｜04:30-06:00】搭建路线：四个阶段、十九个步骤。第一阶段打底座，第二阶段让日志变成能办的工单，第三阶段让AI上岗，第四阶段真实攻击验证并交付。每个阶段的主讲人会在章节页亮明。"))
    return S
