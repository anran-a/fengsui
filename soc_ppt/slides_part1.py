# -*- coding: utf-8 -*-
"""幻灯片 第1部分：开场(项目经理) + Part1 安全检测与处置(网络安全工程师) S1-S16"""
from ppt_lib import *

def part1():
    S = []
    # ---------- S1 封面 ----------
    S.append(dict(kicker=None, title=None, els=[
        dict(k='p', x=0, y=0, w=PW, h=2.2, f=PANEL2),
        dict(k='t', x=0, y=0.55, w=PW, h=0.4, ls=[("2026 年世界职业院校技能大赛 · 总决赛", 16, CYAN, True)], a='c'),
        dict(k='t', x=0, y=1.05, w=PW, h=0.9, ls=[("「天工开物」SOC 智能安全运营闭环平台", 40, TXT, True)], a='c'),
        dict(k='t', x=0, y=2.45, w=PW, h=0.45, ls=[("从一条告警，到一次有人负责、有人批准、有迹可循的闭环处置", 17, SUB, False)], a='c'),
        dict(k='chip', x=2.17, y=3.45, w=2.2, h=0.75, t="项目经理\n统筹 · 汇报", f=PANEL, tc=CYAN, s=13),
        dict(k='chip', x=4.57, y=3.45, w=2.2, h=0.75, t="网络安全工程师\n检测 · 处置", f=PANEL, tc=GREEN, s=13),
        dict(k='chip', x=6.97, y=3.45, w=2.2, h=0.75, t="运维工程师\n部署 · 保障", f=PANEL, tc=BLUE, s=13),
        dict(k='chip', x=9.37, y=3.45, w=2.2, h=0.75, t="AI应用开发工程师\n智能体研发", f=PANEL, tc=ORANGE, s=13),
        dict(k='t', x=0, y=4.75, w=PW, h=0.4, ls=[("参赛队伍：×××职业学院 ×××队（请替换为校名与队名）", 13, SUB, False)], a='c'),
        dict(k='t', x=0, y=5.15, w=PW, h=0.4, ls=[("队员：张×× · 李×× · 王×× · 赵××（请替换为成员姓名）", 13, SUB, False)], a='c'),
    ], notes="【项目经理｜00:00-01:30】开场白：各位评委老师好，我们是×××队。今天向各位汇报的项目是「天工开物」SOC智能安全运营闭环平台。它不是一张监控大屏，而是一套让告警走到终点的工作系统：日志进来，有人研判、有人批准、有机器执行、全程留痕。项目由我们4名同学分工完成，接下来一小时将由四位队员依次主讲。"))
    # ---------- S2 目录·分工 ----------
    rows = [["篇章", "内容", "主讲", "时长"],
            ["01  项目全景与团队", "痛点 · 定位 · 链路 · 搭建历程 · 技术选型", "项目经理", "11 min"],
            ["02  安全检测与处置体系", "边界拓扑 · 日志采集 · 事件定义 · 攻击实战", "网络安全工程师", "13 min"],
            ["03  稳定运行与工程化保障", "基础设施 · 可观测 · CMDB · 部署纪律", "运维工程师", "13 min"],
            ["04  多智能体智能研判", "三岗制 · 三权分立 · 动作安全 · 提示词工程", "AI应用开发工程师", "13 min"],
            ["05  创新总结与应用价值", "六大创新 · 应用价值 · 职业素养 · 展望", "项目经理", "10 min"]]
    S.append(dict(kicker="OVERVIEW", title="汇报目录 · 四人接力 · 一小时", els=[
        dict(k='tbl', x=MX, y=1.7, cw=[3.3, 4.9, 2.2, 1.4], rows=rows, fs=14, hfs=13, rh=0.72),
        dict(k='t', x=MX, y=6.15, w=CW, h=0.5, ls=[("团队协作方式：每章结束由主讲人一句话交接，全程互备补台；第二章起每章含一段现场演示动线。", 13, SUB, False)]),
    ], notes="【项目经理｜01:30-03:00】介绍汇报结构：共五章，四人接力，我负责开场和收尾，中间三章分别由网络安全工程师、运维工程师、AI应用开发工程师主讲，每人约 13 分钟。我们按真实岗位分工，也和系统里的AI岗位一一对应，这个「人机同构」设计稍后会重点展开。"))
    # ---------- S3 痛点 ----------
    pains = [("告警看不过来", "海量告警 · 大量误报\n没有人逐条研判", RED),
             ("AI 结论不敢信", "黑盒输出 · 模型幻觉\n甚至让模型直接拼命令", ORANGE),
             ("批了不敢执行", "高危动作直接落生产\n出错没有回退", BLUE),
             ("执行完没人知道", "动作无留痕\n结果无人回执 · 无法复盘", GREEN)]
    els = []
    for i, (t, d, c) in enumerate(pains):
        x = MX + i*(2.95+0.11)
        els += [dict(k='p', x=x, y=1.75, w=2.95, h=2.5, f=PANEL, ln="24405F"),
                dict(k='t', x=x+0.15, y=1.95, w=2.65, h=0.5, ls=[(t, 16, c, True)], a='c'),
                dict(k='t', x=x+0.15, y=2.55, w=2.65, h=1.5, ls=[(d, 12.5, SUB, False)], a='c')]
    els += [dict(k='t', x=MX, y=4.65, w=CW, h=0.5,
            ls=[("传统 SOC 的困境：告警平台只「报」不「办」——从告警到处置，最后一步永远靠人肉。", 15, TXT, True)]),
        dict(k='p', x=MX, y=5.35, w=CW, h=1.15, f=PANEL2),
        dict(k='t', x=MX+0.3, y=5.55, w=CW-0.6, h=0.8,
            ls=[("我们的切入点：把「处置的最后一公里」做成工程系统——安全运营的价值不在发现，而在闭环。", 14.5, CYAN, True)])]
    S.append(dict(kicker="PART 01 · 项目全景", title="安全运营的四道坎", els=els,
        notes="【项目经理｜03:00-05:00】讲四个痛点：一是告警洪水，看不过来；二是引入AI后结论不敢信，模型幻觉甚至直接拼命令；三是就算批了也不敢执行，高危动作直接动生产；四是执行完没人知道，无法复盘。所以传统SOC只解决「发现」，不解决「办」。我们的切入点就是这最后一公里。"))
    # ---------- S4 定位 ----------
    S.append(dict(kicker="PART 01 · 项目全景", title="项目定位：一句承诺，四个支点", els=[
        dict(k='p', x=MX, y=1.7, w=CW, h=1.55, f=PANEL2),
        dict(k='t', x=MX+0.4, y=1.95, w=CW-0.8, h=1.1,
            ls=[("把「设备日志」变成「有人负责、有审批、可执行、可复盘」的工单闭环。", 20, CYAN, True), ("—— 它不是一个监控大屏，是一套能干活的运营系统。", 13, SUB, False)]),
        dict(k='chip', x=MX, y=3.65, w=2.95, h=1.0, t="有人负责\n三岗制派工 · 令牌租约", f=PANEL, tc=CYAN, s=13),
        dict(k='chip', x=3.66, y=3.65, w=2.95, h=1.0, t="有审批\n人工闸门 · 飞书卡片", f=PANEL, tc=GREEN, s=13),
        dict(k='chip', x=6.72, y=3.65, w=2.95, h=1.0, t="可执行\n动作快照 · 白名单闸门", f=PANEL, tc=BLUE, s=13),
        dict(k='chip', x=9.78, y=3.65, w=2.95, h=1.0, t="可复盘\n七阶段 trace · 全留痕", f=PANEL, tc=ORANGE, s=13),
        dict(k='t', x=MX, y=5.15, w=CW, h=1.3,
            ls=[("明确不做的事（边界即设计）：", 14, TXT, True),
                ("· 不做无人值守自动处置——写操作必须人工批准；  · 不做资产平台替代品——CMDB 只保留声明层；", 13, SUB, False),
                ("· 不堆砌开源组件——每个引入都要回答「为什么非它不可」。", 13, SUB, False)]),
    ], notes="【项目经理｜05:00-07:00】我们的定位一句话：把设备日志变成有人负责、有审批、可执行、可复盘的工单闭环。四个支点对应后面四章的技术展开。同样重要的是边界：我们明确不做无人值守自动处置，写操作必须人批准；不做大而全的资产平台。会做减法，是工程成熟度的表现。"))
    # ---------- S5 全景链路 ----------
    S.append(dict(kicker="PART 01 · 项目全景", title="全景链路：一次告警的完整生命周期", els=[
        dict(k='chev', x=MX, y=2.0, w=CW, h=0.85,
             items=["① 设备日志", "② Graylog\n归一聚合", "③ soc-bridge\n建单富化", "④ AI 三岗\n研判", "⑤ 飞书卡片\n人工审批", "⑥ 执行器\n落地", "⑦ 回执卡片", "⑧ 关单复盘"], s=11),
        dict(k='t', x=MX, y=3.05, w=CW, h=0.35,
            ls=[("rsyslog/syslog/WAF    ·137 日志中枢    ·138 工单中枢    ·113 Agent 大脑    飞书值班群    ·139/.138    ·138    trace 归档", 11, FAINT, False)]),
        dict(k='p', x=MX, y=3.7, w=5.95, h=2.5, f=PANEL, ln="24405F"),
        dict(k='t', x=MX+0.25, y=3.9, w=5.45, h=2.1,
            ls=[("上行：数据通道", 14, CYAN, True),
                ("日志与指标逐层收敛：异构日志 → 统一字段 → 聚合成「一件事」→ 工单。", 12.5, SUB, False),
                ("每一层只做一件事，故障时一眼看出卡在哪一段。", 12.5, SUB, False)]),
        dict(k='p', x=6.78, y=3.7, w=5.95, h=2.5, f=PANEL, ln="24405F"),
        dict(k='t', x=7.03, y=3.9, w=5.45, h=2.1,
            ls=[("下行：动作通道", 14, ORANGE, True),
                ("动作逐层收紧：AI 提案 → 人批准 → 快照固化 → 白名单执行。", 12.5, SUB, False),
                ("下行每经过一层，自由度就少一分——这就是安全边界。", 12.5, SUB, False)]),
    ], notes="【项目经理｜07:00-08:00，随后交接】这条链路是全项目的地图：设备日志进Graylog归一聚合，soc-bridge建工单并富化，三个AI岗位机器人领单研判，需要动作的推飞书卡片等人工批准，执行器按快照落地，结果回执、七阶段留痕后关单。上行是数据逐层收敛，下行是动作逐层收紧——记住这个不对称，后面三位同事会分别展开。下面交给网络安全工程师。"))
    # ---------- S8 章节页 Part1 ----------
    S.append(dict(kicker=None, title=None, bg=PANEL2, els=[
        dict(k='t', x=MX, y=1.5, w=CW, h=0.5, ls=[("PART 02", 15, CYAN, True)]),
        dict(k='t', x=MX, y=2.0, w=CW, h=0.9, ls=[("安全检测与处置体系", 36, TXT, True)]),
        dict(k='t', x=MX, y=3.05, w=CW, h=0.5, ls=[("主讲：网络安全工程师 ｜ 约 13 分钟 ｜ 11:00-24:00", 15, SUB, False)]),
        dict(k='chev', x=MX, y=4.0, w=CW, h=0.75, items=["真实边界拓扑", "五通道采集", "归一化", "事件定义", "攻击实战", "处置红线"], s=12.5),
        dict(k='t', x=MX, y=5.1, w=CW, h=0.5, ls=[("本章回答：告警从哪里来？怎么保证它是真的？来了怎么办？", 14, CYAN, False)]),
    ], notes="【网络安全工程师｜11:00前后】接棒：谢谢项目经理。我负责讲检测与处置这一段：我们怎么把真实设备的日志收上来，怎么把噪声聚合成值得研判的事件，以及一次真实攻击打进来时系统怎么反应。先看边界拓扑。"))
    # ---------- S9 边界拓扑 ----------
    S.append(dict(kicker="PART 02 · 安全检测与处置", title="真实防护边界：商用设备 + 自建 WAF 串接", els=[
        dict(k='chev', x=MX, y=1.8, w=CW, h=0.8,
             items=["山石防火墙 SG-6000\nWAN 172.16.0.2", "奇安信 WAF W1500\n192.168.5.2 / 4.1", "核心交换机\n内网网关 3.254", "内网 192.168.3.0/24\n11 台主机全部静态化"], s=12),
        dict(k='p', x=MX, y=3.0, w=5.95, h=3.3, f=PANEL, ln="24405F"),
        dict(k='t', x=MX+0.25, y=3.2, w=5.45, h=2.9,
            ls=[("边界串接改造（本项目亲手完成）", 14, CYAN, True),
                ("· 原拓扑：内网二层直连交换机，同网段攻击完全绕过防火墙与 WAF；", 12.5, SUB, False),
                ("· 改造后：流量强制过 山石FW → 奇安信WAF 两道闸，攻击流量必留痕；", 12.5, SUB, False),
                ("· 11 台主机由 DHCP 全部改静态地址，网关统一收口到 .254；", 12.5, SUB, False),
                ("· 全网时钟统一到 PVE 的 chrony 授时——日志时间可信是检索的前提。", 12.5, SUB, False)]),
        dict(k='p', x=6.78, y=3.0, w=5.95, h=3.3, f=PANEL, ln="24405F"),
        dict(k='t', x=7.03, y=3.2, w=5.45, h=2.9,
            ls=[("设备与工具的真实性", 14, GREEN, True),
                ("· 山石 SG-6000-A2700、奇安信 W1500 均为真实商用设备；", 12.5, SUB, False),
                ("· 自建 WAF：nginx 1.24 + ModSecurity 3 + OWASP CRS 3.3.5，921 条规则；", 12.5, SUB, False),
                ("· OPNsense 26.7 防火墙 + BIND9 DNS + postfix 邮件，全部从零部署；", 12.5, SUB, False),
                ("· 奇安信 WAF 仅接受真浏览器管理——我们用 Playwright 完成其日志外发配置。", 12.5, SUB, False)]),
    ], notes="【网络安全工程师｜12:00-14:00】我们不是模拟环境：边界是真实商用设备——山石防火墙、奇安信WAF，加上一台自建的nginx+ModSecurity。重点讲我们发现的拓扑盲区：原来内网二层直连，同网段攻击根本不经过防火墙，什么告警都不会有。我们亲手做了边界串接改造，把流量强制赶进两道闸，11台主机静态化、时钟统一。改造是这次比赛里最有成就感的一件事。"))
    # ---------- S10 采集五通道 ----------
    rows = [["日志 / 指标", "来源", "通道与端口", "工程约束"],
            ["防火墙 filterlog · 山石 event/threat", ".142 .147", "syslog / UDP 1514", "山石报文头是序列号，需查表还原设备名"],
            ["nginx 访问 / 错误日志", ".139", "syslog / UDP 1514", "nginx 原生 syslog 仅支持 UDP"],
            ["ModSecurity 审计日志", ".139", "Raw TCP 1517", "Graylog 7 的 TCP 输入不解析，必须 RawTCP"],
            ["设备资源指标", ".142/.147", "SNMP v2c / 161", ".142 装不了插件，改用自带 bsnmpd"],
            ["主机与安全运营指标", "各主机 / Graylog", "HTTP 9100 / 9201", "自研 sec_exporter 汇总成安全指标"]]
    S.append(dict(kicker="PART 02 · 安全检测与处置", title="日志采集：五条通道，按协议分流", els=[
        dict(k='tbl', x=MX, y=1.75, cw=[3.1, 1.7, 2.9, 4.4], rows=rows, fs=12, hfs=12, rh=0.62),
        dict(k='p', x=MX, y=5.6, w=CW, h=0.95, f=PANEL2),
        dict(k='t', x=MX+0.3, y=5.78, w=CW-0.6, h=0.6,
            ls=[("设计原则：按端口分流而不是按内容猜——协议是硬约束，新增设备只加通道，不碰存量解析。", 14, CYAN, True)]),
    ], notes="【网络安全工程师｜11:00-12:30】采集层我们按协议分流：防火墙和山石走UDP 1514，ModSecurity审计日志走Raw TCP 1517——因为Graylog 7的TCP输入不解析，这是踩过坑才知道的；指标走SNMP和HTTP。原则是按端口分流不按内容猜，新增设备不碰存量。"))
    # ---------- S11 归一化 ----------
    S.append(dict(kicker="PART 02 · 安全检测与处置", title="归一化：8 条规则链，把异构日志熨成一种形状", els=[
        dict(k='chev', x=MX, y=1.8, w=CW, h=0.8,
             items=["规则00 去环噪声", "规则01-08\n按 log_type 分流", "规则10 山石通用\n序列号查表", "规则11 山石威胁\nattacker/victim", "Stream security\n统一索引"], s=11.5),
        dict(k='p', x=MX, y=3.0, w=5.95, h=3.35, f=PANEL, ln="24405F"),
        dict(k='t', x=MX+0.25, y=3.2, w=5.45, h=2.95,
            ls=[("统一字段（下游一切的基础）", 14, CYAN, True),
                ("log_type · device · src_ip/dst_ip · action · severity · rule_id · http_status · uri_path · direction", 12.5, GREEN, False),
                ("AI 研判、事件定义、关联分析读的都是这一套字段——字段不稳，上层全塌。", 12.5, SUB, False)]),
        dict(k='p', x=6.78, y=3.0, w=5.95, h=3.35, f=PANEL, ln="24405F"),
        dict(k='t', x=7.03, y=3.2, w=5.45, h=2.95,
            ls=[("两条用事故换来的工程铁律", 14, ORANGE, True),
                ("· 一个 Pipeline 只挂一条规则：当前 Graylog 7.0.16 多规则只有第一条生效，其余静默失效——这是最危险的坑；", 12.5, SUB, False),
                ("· 山石日志不能按主机名识别：报文头第二字段是序列号，我们建了 serial→设备名 CSV 查表，加一台设备=加一行，规则零改动。", 12.5, SUB, False)]),
    ], notes="【网络安全工程师｜12:30-14:00】归一化是把异构日志熨成统一字段：log_type、device、源目的IP、动作、严重级。下游AI研判和事件定义读的都是这套字段。讲两条铁律：这版Graylog一个Pipeline挂多条规则只有第一条生效，静默失效最难排查；山石日志头是序列号不是主机名，我们用CSV查表解决，扩展设备零改规则。"))
    # ---------- S11b 技术难点① ----------
    S.append(dict(kicker="PART 02 · 安全检测与处置", title="技术难点 ①：Graylog 7 的「静默失效」陷阱（踩坑实录）", els=[
        dict(k='p', x=MX, y=1.75, w=5.95, h=3.45, f=PANEL, ln="24405F"),
        dict(k='t', x=MX+0.25, y=1.93, w=5.45, h=3.1,
            ls=[("三个不报错的坑（每个都真实踩过）", 14, ORANGE, True),
                ("① 一个 Pipeline 挂多条规则 → 只有第一条生效，其余静默失效——无报错、无日志，最难排查；", 12, SUB, False),
                ("② 规则语言没有 if/else → 条件全部写进 when 子句，「先判后覆盖」拆成多 stage 用 !has_field() 兜底；", 12, SUB, False),
                ("③ 规则 title 与源码 rule \"名字\" 差一个字 → Cannot resolve rule，整条 Pipeline 空转；PUT 撞唯一索引 → 一律先删后建。", 12, SUB, False),
                ("对策：把「一条 Pipeline 只挂一条规则」写成部署脚本的硬约束，幂等部署（先删同名再建）。", 12.5, GREEN, False)]),
        dict(k='p', x=6.78, y=1.75, w=5.95, h=3.45, f="0D1117", ln="24405F"),
        dict(k='t', x=7.0, y=1.93, w=5.5, h=3.1,
            ls=[("# graylog/pipeline_sec_normalize.py（原文）", 12, GREEN, True),
                ("# 本环境(Graylog 7.0.16)的规则语言不支持 if/else 块", 11.5, TXT, False),
                ("# 条件分支一律改为：把判断写进 when 子句；", 11.5, TXT, False),
                ("# 「先判后覆盖」拆成多个 stage，用 !has_field() 兜底", 11.5, TXT, False),
                ("def csv_regex():  # filterlog 是 23 列 CSV", 11.5, CYAN, False),
                ('    parts = [r"(\\d+)"] + [r"([^,]*)"] * 22', 11.5, TXT, False),
                ('    return r"filterlog\\[\\d+\\]: " + ",".join(parts), names', 11.5, TXT, False),
                ("", 6, TXT, False),
                ("▲ 节选自 graylog/pipeline_sec_normalize.py，函数体未改动", 10.5, FAINT, False)]),
        dict(k='chip', x=MX, y=5.45, w=CW, h=0.6, t="实操屏演示：Graylog REST 只读接口列出 12 条事件定义与 8 条 pipeline 规则，并对照本页源码讲读", f=PANEL2, tc=CYAN, s=12.5),
        dict(k='t', x=MX, y=6.25, w=CW, h=0.5,
            ls=[("方法论沉淀：静默失效的教训推广为「部署脚本必须回读校验」——事件定义部署后回读绑定关系，没绑上=不建单。", 13, SUB, False)]),
    ], notes="【网络安全工程师｜归一化后，约2分钟】讲我们踩过的最险的坑：这版Graylog一个Pipeline挂多条规则只有第一条生效，静默失效——不报错，日志对不上才知道。对策是部署脚本化：一条Pipeline一条规则、先删后建保证幂等、部署后回读校验绑定关系。右屏现场用Graylog只读接口列出规则清单，对照源码讲。"))
    # ---------- S11c 技能实现①：日志归一化 ----------
    S.append(dict(kicker="PART 02 · 安全检测与处置", title="技能实现 ①：日志归一化——规则源码逐行讲", els=[
        dict(k='p', x=MX, y=1.7, w=7.3, h=4.55, f="0D1117", ln="24405F"),
        dict(k='t', x=MX+0.22, y=1.85, w=6.9, h=4.3,
            ls=[("# graylog/pipeline_sec_normalize.py · 规则01（渲染后形态，节选）", 12, GREEN, True),
                ('rule "01 firewall filterlog"                 # 一条规则=一个 Pipeline', 11, TXT, False),
                ("when", 11, CYAN, False),
                ('  has_field("message")', 11, TXT, False),
                ('  && contains(to_string($message.message), "filterlog[")', 11, TXT, False),
                ("then", 11, CYAN, False),
                ("  let raw = to_string($message.message);", 11, TXT, False),
                ('  let m = regex("%s", raw, ["f1"…"f23"]);  # 23列CSV正则(脚本注入列名)', 11, TXT, False),
                ('  set_field("log_type", "filterlog");', 11, GREEN, False),
                ('  set_field("event_category", "firewall");', 11, GREEN, False),
                ('  set_field("device", to_string($message.source));', 11, TXT, False),
                ('  set_field("action", to_string(m["f7"]));     # pass/block/reject', 11, TXT, False),
                ('  set_field("src_ip",  to_string(m["f19"]));', 11, TXT, False),
                ('  set_field("dst_ip",  to_string(m["f20"]));', 11, TXT, False),
                ('  set_field("dst_port", to_long(m["f22"]));', 11, TXT, False),
                ("end", 11, CYAN, False),
                ("▲ 节选自生产在用规则；注释为讲解添加，正则以 %s 缩写", 10.5, FAINT, False)]),
        dict(k='p', x=8.05, y=1.7, w=4.68, h=4.55, f=PANEL, ln="24405F"),
        dict(k='t', x=8.27, y=1.88, w=4.24, h=4.2,
            ls=[("技能点拆解", 14, ORANGE, True),
                ("① 分支全在 when：规则语言没有 if/else，条件写进 when、兜底用 !has_field() 拆 stage；", 12, SUB, False),
                ("② 一次正则提取 23 列 CSV → set_field 打成统一字段——下游事件定义与 AI 研判只认这套字段；", 12, SUB, False),
                ("③ 01b 规则再把 block/reject 升 severity=5，事件优先级由此而来；", 12, SUB, False),
                ("④ 部署即代码：规则由 Python 脚本渲染下发，先删后建幂等，杜绝静默失效。", 12, GREEN, False)]),
        dict(k='chip', x=MX, y=6.4, w=CW, h=0.5, t="实操屏联动：Graylog 只读接口展示本规则 + 一条真实 filterlog 的归一化字段结果对照", f=PANEL2, tc=CYAN, s=12),
    ], notes="【网络安全工程师｜13:00前后，约1.5分钟】逐行讲规则01：when承担全部分支（这版Graylog没有if/else）；一次正则提取23列CSV，set_field打成统一字段——事件定义和AI研判读的都是这套字段；01b再把block升severity。强调部署即代码：规则由脚本渲染下发、先删后建幂等。右屏用Graylog只读接口对照一条真实消息的字段结果。"))
    # ---------- S12 事件定义 ----------
    rows = [["定义", "语义判据", "阈值 / 窗口", "分组"],
            ["sec-01 WAF 同源高频拦截", "http_status ≥ 400", "> 20 次 / 5 min", "src_ip"],
            ["sec-02 防火墙同源高频拒绝", "filterlog action:block", "> 20 次 / 5 min", "src_ip"],
            ["sec-03 WAF 严重规则命中", "rule_id 949110 (Anomaly)", "> 0 / 5 min", "src_ip"],
            ["sec-05 山石威胁日志", "threat 类日志出现即告警", "> 0 / 5 min", "threat_name"],
            ["server/service 系列 (7条)", "OOM · 磁盘满 · 崩溃循环 · 服务停止", "按类型分别设定", "device"]]
    S.append(dict(kicker="PART 02 · 安全检测与处置", title="事件定义：12 条判据，把「多条日志」变成「一件事」", els=[
        dict(k='tbl', x=MX, y=1.75, cw=[3.5, 4.1, 2.4, 2.1], rows=rows, fs=12, hfs=12, rh=0.6),
        dict(k='p', x=MX, y=5.52, w=5.95, h=1.35, f=PANEL, ln="24405F"),
        dict(k='t', x=MX+0.25, y=5.66, w=5.45, h=1.1,
            ls=[("上线纪律：干跑算量", 13.5, ORANGE, True),
                ("每个定义上线前先按历史日志干跑：>300 条/天的一律不建——用纪律防告警洪水。", 12, SUB, False)]),
        dict(k='p', x=6.78, y=5.52, w=5.95, h=1.35, f=PANEL, ln="24405F"),
        dict(k='t', x=7.03, y=5.66, w=5.45, h=1.1,
            ls=[("「从未命中」≠ 定义坏了", 13.5, ORANGE, True),
                ("三步排查：同查询跑24h看量 → 有量无命中=阈值/窗口问题 → 无量=数据源没接。", 12, SUB, False),
                ("（12 条中的 sec-04「WAF 5xx 激增」上线以来从未命中——正是用这三步定性为罕见故障，而非定义失效。）", 11.5, SUB, False)]),
    ], notes="【网络安全工程师｜14:00-15:30】事件定义是检测的大脑：12条判据，比如WAF同源5分钟超20次拦截、严重攻击规则命中即告警。两个方法论亮点：一是干跑算量，上线前先算命中量，超300条一天的不建，从源头防洪水；二是我们建立了「从未命中不等于坏了」的排查法，先看有没有日志量，再判定是否定义问题。"))
    # ---------- S13 收敛 ----------
    S.append(dict(kicker="PART 02 · 安全检测与处置", title="告警收敛三招：让洪水变成队列", els=[
        dict(k='p', x=MX, y=1.8, w=3.9, h=2.6, f=PANEL, ln="24405F"),
        dict(k='t', x=MX+0.22, y=2.0, w=3.46, h=2.2,
            ls=[("① 一窗口一单", 15, CYAN, True), ("收敛键 corr_key = 定义ID + 分组值，同源同因的告警 5 分钟内只出一张单。", 12.5, SUB, False)]),
        dict(k='p', x=4.72, y=1.8, w=3.9, h=2.6, f=PANEL, ln="24405F"),
        dict(k='t', x=4.94, y=2.0, w=3.46, h=2.2,
            ls=[("② 复发归并", 15, GREEN, True), ("24h 内同类未结单命中即 recur_count+1，不铺新单，趋势可见。", 12.5, SUB, False)]),
        dict(k='p', x=8.84, y=1.8, w=3.9, h=2.6, f=PANEL, ln="24405F"),
        dict(k='t', x=9.06, y=2.0, w=3.46, h=2.2,
            ls=[("③ 卡住即拆新单并提级", 15, ORANGE, True), ("收敛键命中但旧单已卡 6h：拆新单提级——收敛永远不能变成瞒报。", 12.5, SUB, False)]),
        dict(k='p', x=MX, y=4.75, w=CW, h=1.7, f=PANEL2),
        dict(k='t', x=MX+0.3, y=4.95, w=CW-0.6, h=1.35,
            ls=[("建单后异步富化：不信事件自带字段，用定义的查询反查 Graylog 取原始样本", 14, TXT, True),
                ("再匹配 topology 定位资产、关联 24h 在途单与 7 天处置历史——AI 研判拿到的不是一条告警，而是一份带证据的案卷。", 13, SUB, False)]),
    ], notes="【网络安全工程师｜15:30-17:00】收敛三招：一窗口一单、复发归并、卡住即拆新单提级。第三招是关键设计——收敛不能变成瞒报，旧单卡住超过6小时就拆新单提级。另外建单后异步富化：系统反查原始日志、定位资产、关联历史，AI拿到的是一份带证据的案卷，不是裸告警。"))
    # ---------- S13b 技能实现②：日志检索 ----------
    S.append(dict(kicker="PART 02 · 安全检测与处置", title="技能实现 ②：日志检索——建单富化的反查实现", els=[
        dict(k='p', x=MX, y=1.7, w=7.3, h=4.55, f="0D1117", ln="24405F"),
        dict(k='t', x=MX+0.22, y=1.85, w=6.9, h=4.3,
            ls=[("# ops/soc_bridge.py L365 gl_search · L465 enrich（注释有删减）", 12, GREEN, True),
                ("def gl_search(query, window_sec, limit=150):", 11, CYAN, False),
                ('    p = "/search/universal/relative?query=%s&range=%d&limit=%d" % (', 11, TXT, False),
                ("        urllib.parse.quote(query), max(60, window_sec), limit)", 11, TXT, False),
                ("    d = gl_get(p, timeout=25)", 11, TXT, False),
                ('    return (d.get("messages") or []), d.get("total_results"), d.get("time")', 11, TXT, False),
                ("", 5, TXT, False),
                ("def enrich(tid, ev):                  # 建单富化：不信事件字段，反查原始日志", 11, CYAN, False),
                ('    query = cfg.get("query") or "*"   # 反查回退 * 曾淹没 2 条真实证据', 11, ORANGE, False),
                ("    if query == \"*\":", 11, TXT, False),
                ('        if ttl_hint.startswith(("server-", "service-")):', 11, TXT, False),
                ('            query = "log_type:system"       # → 只看系统日志', 11, GREEN, False),
                ('        elif ttl_hint.startswith("sec-"):', 11, TXT, False),
                ('            query = "log_type:waf_access"   # → 只看 WAF 日志', 11, GREEN, False),
                ("    window_sec = int(max(60, min(3600, int(window_ms)/1000)))  # 窗口钳制", 11, TXT, False),
                ("▲ 节选：注释与少量前置行有删减（cfg/ttl_hint 等装配省略）", 10.5, FAINT, False)]),
        dict(k='p', x=8.05, y=1.7, w=4.68, h=4.55, f=PANEL, ln="24405F"),
        dict(k='t', x=8.27, y=1.88, w=4.24, h=4.2,
            ls=[("技能点拆解", 14, ORANGE, True),
                ("① 相对检索封装：Graylog REST，quote() 编码防查询注入；", 12, SUB, False),
                ("② max(60, window) 最小窗保护 + 3600 上限钳制——窗口失真样本就不稳；", 12, SUB, False),
                ("③ 泛查询收窄：按定义标题前缀落到 log_type——「256 条例行日志淹没 2 条真实证据」的事故不再复发；", 12, SUB, False),
                ("④ 返回 messages + total_results：样本与总量都给研判，覆盖率可算。", 12, SUB, False)]),
        dict(k='chip', x=MX, y=6.4, w=CW, h=0.5, t="实操屏联动：curl /api/tickets/{id} 看真实工单 ctx（samples / src_ips / total_matches）与检索语句对照", f=PANEL2, tc=CYAN, s=12),
    ], notes="【网络安全工程师｜16:00前后，约1.5分钟】检索两层：gl_search 把 Graylog 相对检索封装成三个返回值——样本、总量、耗时；enrich 反查时最关键的是泛查询收窄——我们真出过256条例行日志淹没2条真实证据的事故，所以按标题前缀强制收窄。右屏curl一张真实工单的ctx，样本、来源IP统计、总量对得上。"))
    # ---------- S14 实战120秒 ----------
    S.append(dict(kicker="PART 02 · 安全检测与处置", title="实战验证：一次真实攻击的 120 秒", els=[
        dict(k='chev', x=MX, y=1.85, w=CW, h=0.85,
             items=["4.x 攻击机\n发起高频攻击", "WAF 丢包拦截\n日志留痕", "sec-01 命中\n自动建单推卡", "开物研判\n查频次/UA/规则", "提案 waf_block_ip\n等人工批准", "批准后 nginx deny\n落地生效", "回执 + trace 全绿\n关单复盘"], s=10.5),
        dict(k='p', x=MX, y=3.1, w=5.95, h=3.1, f=PANEL, ln="24405F"),
        dict(k='t', x=MX+0.25, y=3.3, w=5.45, h=2.7,
            ls=[("机器段：端到端 13~15 秒", 15, GREEN, True),
                ("· 从攻击日志入库到卡片送达值班群：秒级；", 12.5, SUB, False),
                ("· 研判证据链：攻击频次、User-Agent、命中规则、资产归属，全部反查自原始日志；", 12.5, SUB, False),
                ("· 人工等待不占用链路——批准前后系统状态各自可追溯。", 12.5, SUB, False)]),
        dict(k='p', x=6.78, y=3.1, w=5.95, h=3.1, f=PANEL, ln="24405F"),
        dict(k='t', x=7.03, y=3.3, w=5.45, h=2.7,
            ls=[("人的位置：唯一的扳机", 15, ORANGE, True),
                ("· 卡片只有 need_approval 状态才出现「批准/驳回」按钮；", 12.5, SUB, False),
                ("· 测试机也曾被自动封禁（TTL 到期自动解封）——系统连「误伤自己」都留了退路；", 12.5, SUB, False),
                ("· 两轮真实攻击验证跑通了全链路，也暴露并推动了拓扑盲区修复。", 12.5, SUB, False)]),
    ], notes="【网络安全工程师｜17:00-19:00】这是我们的实战案例：攻击机对WAF发起高频攻击，WAF丢包拦截留痕，sec-01命中自动建单推卡，开物机器人查频次查UA查规则提出封禁提案，人点批准，nginx deny落地，回执关单。机器段端到端13到15秒。特别说一个细节：测试时我们自己也被WAF封过——但封禁带TTL自动解封，系统连误伤自己都留了退路。"))
    # ---------- S14b 实操演示① ----------
    S.append(dict(kicker="PART 02 · 安全检测与处置", title="实操演示 ①：受控攻击复现（双屏联动）", els=[
        dict(k='p', x=MX, y=1.75, w=4.9, h=4.5, f=PANEL, ln="24405F"),
        dict(k='t', x=MX+0.22, y=1.92, w=4.46, h=4.15,
            ls=[("现场脚本（workspace 真实脚本 waf_attack_test.py）", 14, ORANGE, True),
                ("① 经 4.x 段攻击机对 WAF 发 SQLi 特征请求 ×25——精确凑中 sec-01「5 分钟 20 次」阈值，不做任何破坏性利用；", 12, SUB, False),
                ("② XSS / 路径穿越 / 后台探测各 ×2 作对照样本；", 12, SUB, False),
                ("③ 大屏看 sec-01 建单 → 飞书卡片 → 开物研判：查频次 / UA / 命中规则 / 资产归属，证据不足不下结论；", 12, SUB, False),
                ("④ 本次流量不带指纹 → 走真实处置路径：提案 waf_block_ip → 批准 → nginx deny（TTL 解封）。", 12, SUB, False),
                ("话术：", 13, CYAN, True),
                ("「25 次请求是算出来的——刚好过阈值、又不构成攻击面。检测工程的艺术在阈值，不在堆告警。」", 12, GREEN, False)]),
        dict(k='img', path='/home/hermes/fengsui/soc_ppt/img/board.png', x=5.75, y=1.75, w=6.98),
        dict(k='t', x=5.75, y=6.5, w=6.98, h=0.35,
            ls=[("▲ 生产大屏实录（2026-11-30 15:56 截取）：队列 · 在途工单 · AI 执行流 · 七阶段处置轨迹", 10.5, FAINT, False)]),
        dict(k='chip', x=MX, y=6.42, w=4.9, h=0.5, t="现场演示安全纪律：全程只读 · 人工仅点一次「批准」(封禁为系统动作·TTL解封)", f=PANEL2, tc=ORANGE, s=11.5),
    ], notes="【网络安全工程师｜实战页后穿插，约2分钟】双屏联动演示：我讲PPT，操作屏由队员运行受控攻击脚本。请评委注意大屏队列：sec-01新单出现即检测链路活的证明，飞书卡片送达即通知链路证明，批准后封禁落地即处置闭环证明。强调纪律：脚本不带自测指纹（提示词里的 WAFTEST/测试机源指纹是另一套机制），走的是真实攻击处置路径，更有说服力；全程只读，人工写操作仅这一次「批准」点击——封禁本身是批准触发的系统动作，TTL 到期自动解封。"))
    # ---------- S15 快车道 ----------
    S.append(dict(kicker="PART 02 · 安全检测与处置", title="快车道执行器：waf_ctl 的四重自保", els=[
        dict(k='chev', x=MX, y=1.9, w=CW, h=0.8,
             items=["动作白名单\n5 个 waf_* 枚举", "nginx -t 先验证\n语法不对不动手", "失败即时还原\n黑名单文件回滚", "TTL 自动解封\n拒绝永久误伤", "全程写 trace\n每一步可审计"], s=12),
        dict(k='p', x=MX, y=3.15, w=5.95, h=3.0, f=PANEL, ln="24405F"),
        dict(k='t', x=MX+0.25, y=3.35, w=5.45, h=2.6,
            ls=[("为什么执行器「笨」是优点", 14, CYAN, True),
                ("执行器不读 AI 的结论文本、不接受命令行参数，只读服务端固化的动作快照——", 12.5, SUB, False),
                ("它没有「发挥空间」，所以没有「发挥事故」。", 12.5, GREEN, False)]),
        dict(k='p', x=6.78, y=3.15, w=5.95, h=3.0, f=PANEL, ln="24405F"),
        dict(k='t', x=7.03, y=3.35, w=5.45, h=2.6,
            ls=[("封禁红线（写进提示词+执行层）", 14, RED, True),
                ("· 内网地址、台账资产、掩码过宽 → 禁止封禁提案，只能 observe；", 12.5, SUB, False),
                ("· 封错一台内网 DNS 的代价远大于放过一个攻击 IP——比例感是安全工程师的核心素养。", 12.5, SUB, False)]),
    ], notes="【网络安全工程师｜19:00-21:00】快车道是封禁动作的执行器，四重自保：白名单枚举动作、nginx -t先验证、失败即时还原、TTL自动解封。它刻意设计得很笨：不读AI的结论文本，只认快照。还有封禁红线：内网地址和台账资产禁止封，因为封错一台内网DNS的代价远大于放过一个攻击IP。"))
    # ---------- S16 红线与盲区 ----------
    S.append(dict(kicker="PART 02 · 安全检测与处置", title="安全红线与盲区自曝：知道「系统不知道什么」", els=[
        dict(k='p', x=MX, y=1.8, w=5.95, h=2.9, f=PANEL, ln="24405F"),
        dict(k='t', x=MX+0.25, y=2.0, w=5.45, h=2.5,
            ls=[("三条不可逾越的红线", 14, RED, True),
                ("① sec-* 安全告警永不被维护窗口静音——部署再忙，安全告警不能停；", 12.5, SUB, False),
                ("② 高危动作（severity=high 或未标注）必须二次确认——防止空值绕闸；", 12.5, SUB, False),
                ("③ 生产库不裸改，状态变更一律走 API 留 trace。", 12.5, SUB, False)]),
        dict(k='p', x=6.78, y=1.8, w=5.95, h=2.9, f=PANEL, ln="24405F"),
        dict(k='t', x=7.03, y=2.0, w=5.45, h=2.5,
            ls=[("我们主动发现的盲区", 14, ORANGE, True),
                ("· 两轮攻击验证发现：同网段二层攻击完全不经防火墙/WAF，12 条定义全部无效；", 12.5, SUB, False),
                ("· 应对：推动边界串接改造 + 奇安信 WAF 日志接入 Graylog；", 12.5, SUB, False),
                ("· 诚实的边界比虚假的覆盖更接近专业。", 12.5, GREEN, False)]),
        dict(k='p', x=MX, y=5.05, w=CW, h=1.35, f=PANEL2),
        dict(k='t', x=MX+0.3, y=5.25, w=CW-0.6, h=1.0,
            ls=[("本章小结：采集按协议分流 · 判据干跑算量 · 收敛不瞒报 · 执行有自保 · 红线内化于心。下面请运维工程师讲系统怎么稳定跑起来。", 14, CYAN, True)]),
    ], notes="【网络安全工程师｜21:00-23:00，交接】最后讲红线和盲区。三条红线：安全告警永不静音、高危动作二次确认、生产库不裸改。同时我们主动向评委报告一个盲区：同网段二层攻击绕过全部检测——我们已经做了边界改造并在持续补盲。知道系统不知道什么，比宣称无所不能更专业。下面交给运维工程师。"))
    return S
