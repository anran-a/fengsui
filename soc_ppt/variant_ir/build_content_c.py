# -*- coding: utf-8 -*-
"""内容 C：成效实测 + 创新 + 价值 + 结尾（S28-S37）"""
from build_common import *

def content_c():
    S = []
    # 章节页：成效与创新
    S.append(dict(kicker=None, title=None, els=[
        dict(k='t', x=MX, y=1.9, w=CW, h=0.5, ls=[("OUTCOME", 16, ACC, True)]),
        dict(k='t', x=MX, y=2.4, w=CW, h=1.2, ls=[("成效实测与创新", 34, INK, True)]),
        dict(k='t', x=MX, y=3.5, w=CW, h=0.4, ls=[("数字都是 2026-12-01 09:21 刚取的——系统此刻仍在生产环境运转", 14, SUB, False)]),
        dict(k='p', x=MX, y=4.05, w=CW, h=0.02, f=LINE),
        dict(k='t', x=MX, y=4.3, w=CW, h=0.4, ls=[("本章：成效 KPI · 六大创新 · 被否决的选项 · 应用价值 · 边界与展望", 13, INK, False)]),
        dict(k='t', x=MX, y=4.9, w=CW, h=0.4, ls=[("主讲：项目经理", 13, SUB, False)]),
        dict(k='p', x=PW-MX-2.6, y=1.9, w=2.6, h=2.4, f=PANEL, ln=LINE),
        dict(k='t', x=PW-MX-2.5, y=2.4, w=2.4, h=1.6, ls=[("05", 52, ACC, True)], a='c'),
    ], notes="【项目经理｜36:00前后】最后阶段：成效、创新、价值、边界。所有数字都是今早刚取的。"))
    # 成效 KPI
    S.append(dict(kicker="OUTCOME", title="成效实测：生产环境的真实数字", sub="2026-12-01 09:21 取证 · 每一项都可现场复核", els=[
        dict(k='p', x=MX, y=1.6, w=3.9, h=1.5, f=PANEL, ln=LINE, anim_group=1),
        dict(k='t', x=MX+0.2, y=1.78, w=3.5, h=1.2, ls=[("92 张", 30, ACC, True), ("生产工单总量", 12.5, SUB, False)], anim_group=1),
        dict(k='p', x=4.72, y=1.6, w=3.9, h=1.5, f=PANEL, ln=LINE, anim_group=1),
        dict(k='t', x=4.92, y=1.78, w=3.5, h=1.2, ls=[("87 张", 30, ACC2, True), ("closed 正常闭环终态", 12.5, SUB, False)], anim_group=1),
        dict(k='p', x=8.84, y=1.6, w=3.9, h=1.5, f=PANEL, ln=LINE, anim_group=1),
        dict(k='t', x=9.04, y=1.78, w=3.5, h=1.2, ls=[("13~15s", 30, WARN, True), ("机器段端到端时延", 12.5, SUB, False)], anim_group=1),
        dict(k='p', x=MX, y=3.3, w=3.9, h=1.5, f=PANEL, ln=LINE, anim_group=2),
        dict(k='t', x=MX+0.2, y=3.48, w=3.5, h=1.2, ls=[("9/9", 30, ACC, True), ("监控抓取目标全 UP", 12.5, SUB, False)], anim_group=2),
        dict(k='p', x=4.72, y=3.3, w=3.9, h=1.5, f=PANEL, ln=LINE, anim_group=2),
        dict(k='t', x=4.92, y=3.48, w=3.5, h=1.2, ls=[("0 起", 30, ACC2, True), ("上线以来失控变更", 12.5, SUB, False)], anim_group=2),
        dict(k='p', x=8.84, y=3.3, w=3.9, h=1.5, f=PANEL, ln=LINE, anim_group=2),
        dict(k='t', x=9.04, y=3.48, w=3.5, h=1.2, ls=[("2091 条", 30, WARN, True), ("近 1h 日志入库", 12.5, SUB, False)], anim_group=2),
        dict(k='p', x=MX, y=5.0, w=CW, h=1.3, f=PANEL2, anim_group=3),
        dict(k='t', x=MX+0.35, y=5.2, w=CW-0.7, h=1.0,
            ls=[("夜间自主运转的证据：昨日 15:57 工单 80 张 → 今晨 92 张，新增 12 张全部自主收敛", 14, INK, True),
                ("机器在夜里继续工作，而不是等人上班——「闭环」的最好证明就是它不需要我们盯着。", 13, SUB, False)], anim_group=3),
    ], notes="【项目经理｜36:30-38:30】成效数据：92张工单、87张正常闭环、13到15秒、9/9监控目标、零失控变更。最有说服力的是最后一条：昨天下午15点57分是80张，今晨92张——夜里新增的12张全部自主收敛，机器在夜里继续工作。"))
    # 六大创新
    inn = [("① 三岗制 AI 班组", "组织形态原创：职能窄化 × 权限极小化 × 互为牵制，人机同构"),
           ("② 三权分立 + 动作快照", "提案/批准/执行永不合并，批准即拍照，执行只读照片"),
           ("③ 一窗口一单收敛", "corr_key 同源收敛 + 复发归并 + 卡住拆单提级，收敛不瞒报"),
           ("④ 七阶段全链路 trace", "ingest→reply 每段留痕，大屏与审计同源"),
           ("⑤ 声明层动态 CMDB", "一个 YAML 当唯一事实源，运行态现算，识别幽灵单"),
           ("⑥ 极简工程主义", "纯标准库 7111 行单文件 · 零第三方依赖 · 规则前置省 LLM 成本")]
    els = []
    for i, (t, d) in enumerate(inn):
        x = MX + (i % 2)*6.07; y = 1.7 + (i//2)*1.5
        els += [dict(k='p', x=x, y=y, w=5.95, h=1.35, f=PANEL, ln=LINE, anim_group=(i//2)+1),
                dict(k='t', x=x+0.22, y=y+0.12, w=5.5, h=0.4, ls=[(t, 14.5, ACC, True)], anim_group=(i//2)+1),
                dict(k='t', x=x+0.22, y=y+0.55, w=5.5, h=0.7, ls=[(d, 12, SUB, False)], anim_group=(i//2)+1)]
    els += [dict(k='t', x=MX, y=6.5, w=CW, h=0.4,
            ls=[("创新标准自查：原创性 · 要素整合 · 服务模式优化——每一项都能指到对应的生产页面。", 12.5, FAINT, False)])]
    S.append(dict(kicker="INNOVATION", title="六大创新点", sub="对照评分要素「创新成效」：要素整合 · 新技术应用 · 服务模式优化", els=els,
        notes="【项目经理｜38:30-40:00】六大创新：三岗制班组、三权分立动作快照、一窗口一单收敛、七阶段trace、声明层CMDB、极简工程主义。每一项都对应前面章节的生产页面。"))
    # 被否决的选项
    S.append(dict(kicker="DECISIONS", title="被否决的选项：否决也留痕", sub="选型的另一面——我们同样记录「为什么不那样做」", els=[
        dict(k='p', x=MX, y=1.7, w=5.95, h=1.2, f=PANEL, ln=LINE, anim_group=1),
        dict(k='t', x=MX+0.25, y=1.85, w=5.45, h=0.95, ls=[("AutoOps 天枢底座", 14.5, WARN, True), ("后端源码缺失、法律上不开源 → 否决，自研工单中枢", 12.5, SUB, False)], anim_group=1),
        dict(k='p', x=6.78, y=1.7, w=5.95, h=1.2, f=PANEL, ln=LINE, anim_group=1),
        dict(k='t', x=7.0, y=1.85, w=5.5, h=0.95, ls=[("Alertmanager 告警", 14.5, WARN, True), ("只能发通知、接不回七阶段闭环 → 否决，用事件定义直推", 12.5, SUB, False)], anim_group=1),
        dict(k='p', x=MX, y=3.1, w=5.95, h=1.2, f=PANEL, ln=LINE, anim_group=2),
        dict(k='t', x=MX+0.25, y=3.25, w=5.45, h=0.95, ls=[("无人值守自动处置", 14.5, WARN, True), ("写操作必须人批 → 红线否决，宁可慢不可失控", 12.5, SUB, False)], anim_group=2),
        dict(k='p', x=6.78, y=3.1, w=5.95, h=1.2, f=PANEL, ln=LINE, anim_group=2),
        dict(k='t', x=7.0, y=3.25, w=5.5, h=0.95, ls=[("探活 count_over_time", 14.5, WARN, True), ("样本稀疏会虚报 → 否决，改 offset 二次查询", 12.5, SUB, False)], anim_group=2),
        dict(k='p', x=MX, y=4.6, w=CW, h=1.4, f=PANEL2, anim_group=3),
        dict(k='t', x=MX+0.35, y=4.8, w=CW-0.7, h=1.05,
            ls=[("否决也是选型：架构说明与交接文档专设「明确不做 / 已否决」条目，", 14, INK, True),
                ("每一个「不做」都有理由与代价——这让后来接手的人不必重新踩一遍坑。", 13, SUB, False)], anim_group=3),
    ], notes="【项目经理｜40:00-41:30】被否决的选项同样重要：天枢因为源码缺失否决、Alertmanager因为接不回闭环否决、无人值守因为红线否决、count_over_time因为会虚报否决。每个不做都有理由和代价。"))
    # 应用价值
    S.append(dict(kicker="VALUE", title="应用价值：实用 · 经济 · 可持续", sub="可直接落地中小机构 / 院校实验网", els=[
        dict(k='p', x=MX, y=1.8, w=3.9, h=3.2, f=PANEL, ln=LINE, anim_group=1),
        dict(k='t', x=MX+0.22, y=2.0, w=3.46, h=2.8,
            ls=[("实用性", 15, ACC, True), ("· 直接可用于中小机构、院校实验网；", 12.5, SUB, False), ("· 解决「有日志没人管、有告警没人办」；", 12.5, SUB, False), ("· 契合数字化转型与安全人才缺口需求。", 12.5, SUB, False)], anim_group=1),
        dict(k='p', x=4.72, y=1.8, w=3.9, h=3.2, f=PANEL, ln=LINE, anim_group=2),
        dict(k='t', x=4.94, y=2.0, w=3.46, h=2.8,
            ls=[("经济性", 15, ACC2, True), ("· 全开源组件+云 LLM 按量，零许可成本；", 12.5, SUB, False), ("· 纯标准库零依赖，普通服务器即可部署；", 12.5, SUB, False), ("· 规则前置让 90% 工单不消耗 LLM 调用。", 12.5, SUB, False)], anim_group=2),
        dict(k='p', x=8.84, y=1.8, w=3.9, h=3.2, f=PANEL, ln=LINE, anim_group=3),
        dict(k='t', x=9.06, y=2.0, w=3.46, h=2.8,
            ls=[("可持续性", 15, WARN, True), ("· 经验沉淀为 YAML/提示词/runbook，人走能力留；", 12.5, SUB, False), ("· 判据、红线、纪律全部文档化版本化；", 12.5, SUB, False), ("· 架构即教材：可拆成检测/处置/Agent 三门实训课。", 12.5, SUB, False)], anim_group=3),
        dict(k='t', x=MX, y=5.3, w=CW, h=0.5, ls=[("绿色低碳的一笔：AI 只在「判断」时被调用，重活全部由确定性代码完成——算力花在刀刃上。", 13, SUB, False)], anim_group=4),
    ], notes="【项目经理｜41:30-43:00】应用价值三方面：实用、经济、可持续。绿色低碳：AI只在判断时被调用，重活由确定性代码完成。"))
    # 边界与展望
    S.append(dict(kicker="NEXT", title="诚实的边界与清晰的下一步", sub="清楚系统「不能做什么」，恰是它能被信任的前提", els=[
        dict(k='p', x=MX, y=1.8, w=5.95, h=3.2, f=PANEL, ln=LINE, anim_group=1),
        dict(k='t', x=MX+0.25, y=2.0, w=5.45, h=2.8,
            ls=[("我们知道系统还不完美", 14.5, WARN, True),
                ("· 动作白名单是提示词级约束，代码级校验待加（约 10 行，已排期）；", 12.5, SUB, False),
                ("· 提交者身份尚未强校验；维护窗口内事件暂无补投；", 12.5, SUB, False),
                ("· 同网段二层攻击仍是检测盲区，镜像流量方案在论证。", 12.5, SUB, False)]),
        dict(k='p', x=6.78, y=1.8, w=5.95, h=3.2, f=PANEL, ln=LINE, anim_group=2),
        dict(k='t', x=7.03, y=2.0, w=5.45, h=2.8,
            ls=[("下一步路线图", 14.5, ACC2, True),
                ("· P0：白名单代码级 400 拦截 · 卡单自动落 advised 兜底；", 12.5, SUB, False),
                ("· P1：奇安信 WAF 站点接入，让 WAF 类告警有米下锅；", 12.5, SUB, False),
                ("· P2：交换机镜像流量补同网段盲区 · 弱口令与端口收敛整改。", 12.5, SUB, False)]),
        dict(k='p', x=MX, y=5.3, w=CW, h=1.0, f=PANEL2, anim_group=3),
        dict(k='t', x=MX+0.3, y=5.5, w=CW-0.6, h=0.65,
            ls=[("清楚系统「不能做什么」，恰是它能被信任的前提——这也是工程与玩具的分界线。", 14, ACC, True)]),
    ], notes="【项目经理｜43:00-44:30】我们不回避问题：三项已知缺口每项都有排期。清楚系统不能做什么，恰是它能被信任的前提。"))
    # 演示动线
    S.append(dict(kicker="DEMO", title="演示动线：双屏协同 · 四个角色各有一次实操", sub="左屏讲设计，右屏生产系统实操；全程只读，唯一人工写入是一次「批准」", els=[
        dict(k='chev', x=MX, y=1.8, w=CW, h=0.9, items=["0'\n大屏常驻", "15'\n运维：生产体检", "30'\nAI：实弹射击", "31'\n安工：攻击重放", "42'\nPM：治理取数"], f=ACC, tc="FFFFFF", s=12, anim_group=1),
        dict(k='tbl', x=MX, y=3.0, cw=[1.6, 2.0, 5.5, 3.0], rows=[
            ["时刻", "PPT 页", "右屏演示", "主讲"],
            ["15'", "S9 监控栈", "health · Prometheus up · metrics 三连", "运维工程师"],
            ["30'", "S22 动作安全", "danger_scan 实弹 + 评委任出命令", "AI应用开发工程师"],
            ["31'", "S24 攻击验证", "受控攻击重放 → 建单 → 批准 → 封禁", "网络安全工程师"],
            ["42'", "S29 成效实测", "工单分布统计 + 与大盘核对", "项目经理"]],
            fs=12, hfs=12, rh=0.6, anim_group=2),
        dict(k='t', x=MX, y=6.3, w=CW, h=0.5, ls=[("兜底：全程录屏备播；任一环节超 60 秒无果立即跳下一站——演示为讲解服务。", 13, SUB, False)], anim_group=3),
    ], notes="【项目经理｜44:30-46:30】演示动线：五个时刻四个角色各有实操。三角色分工：主讲不碰键盘、操作员只动手、计时员控时。录屏兜底。"))
    # 结束页
    S.append(dict(kicker=None, title=None, els=[
        dict(k='p', x=0, y=0, w=PW, h=2.2, f=ACC),
        dict(k='t', x=0, y=0.75, w=PW, h=0.8, ls=[("谢谢评委老师", 34, "FFFFFF", True)], a='c'),
        dict(k='t', x=0, y=2.7, w=PW, h=0.9,
            ls=[("让每一条告警，都走到有人负责、有人批准、有迹可循的终点。", 19, ACC, True)], a='c'),
        dict(k='t', x=0, y=3.7, w=PW, h=0.5,
            ls=[("「天工开物」SOC 智能安全运营闭环平台 · 2026 年世界职业院校技能大赛总决赛", 13, SUB, False)], a='c'),
        dict(k='t', x=0, y=4.4, w=PW, h=0.5,
            ls=[("欢迎提问——搭建过程、代码细节、攻防验证、AI 架构，四位队员分别恭候。", 14, SUB, False)], a='c'),
        dict(k='t', x=0, y=5.4, w=PW, h=0.5,
            ls=[("实测基准 2026-12-01 09:21 · 工单 92 张 · 监控 9/9 UP · 每一个数字都可现场复核", 12.5, FAINT, False)], a='c'),
    ], notes="【项目经理｜46:30-48:00】收尾（之后为评委问答）：这套系统证明职业教育的学生不仅能配置设备，更能设计带安全边界的智能系统。谢谢评委，欢迎提问。"))
    return S
