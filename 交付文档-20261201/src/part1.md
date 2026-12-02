# SOC 安全运营闭环平台 · 项目交付文档

| 项目 | 内容 |
|---|---|
| 文档名称 | SOC 安全运营闭环平台项目交付文档 |
| 文档版本 | v1.3（对应平台演进批次 v1.1 / v1.2 / v1.3-UI） |
| 发布日期 | 2026-12-01 |
| 项目环境 | 内网 192.168.3.0/24（隔离训练环境） |
| 项目团队 | 天工开物团队：项目经理、网络安全工程师、运维工程师、AI 应用开发工程师 |
| 密级说明 | 内部资料。本文档不含任何口令与密钥，凭据统一由内部交接文档管理 |

## 文档说明与阅读指引

- 本文描述的是**当前已部署运行**的实现（截至 2026-12-01），不是目标态设计；未落地的规划单列于第 7.4 节。
- 文中带「实测」标注的数字均来自生产环境实时接口或命令输出，**实测时间：2026-12-01 14:50（CST）**；工单分布、资产数等运营数据随时间自然增长，以查询时刻为准。
- 技术细节均引自真实代码与配置（工作区 `ops/`、`graylog/`、生产 `/opt/soc-bridge/`），关键实现给出文件与机制定位，可回溯复核。
- 本文档是交付文档体系的主文档，配套专题文档索引见附录 D。

## 1 项目概述

### 1.1 项目背景与目标

本项目在内网 192.168.3.0/24 环境中，从零搭建了一套**从日志到处置全程闭环的安全运营平台（SOC）**。平台打通「设备日志采集 → 归一化聚合 → 工单编排 → AI 研判 → 人工审批 → 执行处置 → 回执呈现」的完整链路，实现安全事件的分钟级发现、结构化研判、受控处置与全程可审计。

建设目标可归纳为五个「可」：

1. **看得见**：防火墙、WAF、服务器等多源日志与指标统一汇聚，九处展示面覆盖趋势、日志、工单、拓扑、成效五个视角；设备失联有 TCP 探活兜底，解决「日志驱动看不见沉默」的盲区。
2. **判得准**：AI 三岗位机器人按工单类型分域研判，配备只读工具交叉验证，输出结构化结论（verdict / severity / 置信度 / 理由），而非自由文本。
3. **管得住**：AI 在「判断」环节自由发挥、在「动作」环节零自由——动作必须是注册表枚举值或哈希固化的 runbook 步骤，且必须有人按过批准按钮。
4. **动得了**：批准后的处置在目标设备真实落地（WAF 封禁、runbook 运维操作），成败如实回写，不重试、不谎报。
5. **可回放**：工单状态、派工发言、七阶段轨迹、执行日志三路证据链落库，任何一张工单都可以完整还原「谁在哪一步做了什么、花了多久、为什么」。

### 1.2 核心设计理念

**理念一：AI 只在「判断」环节自由发挥，在「动作」环节没有任何自由。** 动作必须是注册表里的枚举值（快车道），或经过哈希固化、逐条扫描的 runbook 步骤（慢车道），且必须有人按过按钮。全链路共六道闸门，只有一道在提示词里，其余全部在代码里（详见第 6.2 节）。

**理念二：状态只有一个真相。** 工单状态只写在 `tickets` 表，派工发言只写在 `turns` 表，阶段轨迹只写在 `trace` 表，各表不越界；任何时刻系统挂掉，都能从库里还原现场。

**理念三：兜底优先于功能。** 每个异步环节都有超时、重试、降级、对账四件套——系统设计的目标不是「不出错」，而是「错了看得见、推得动、可回放」。

### 1.3 交付范围与成果清单

| 类别 | 交付内容 | 规模（实测 2026-12-01） |
|---|---|---|
| 平台软件 | soc-bridge（工单中枢）、feishu-ws（飞书闸门）、logwall（日志墙）、sec-exporter（探活指标）4 个自研服务 | soc-bridge 单文件约 7870 行（纯 Python 标准库） |
| 检测规则 | 告警规则唯一事实源 rules.yaml：12 条现役 + 2 条干跑对照 + 3 条桥内虚拟单 | 部署等价性校验 12/12 空 diff |
| 日志接入 | 7 类日志源（WAF×3、防火墙×2、山石×2、系统日志），5 条采集通道 | 2 个 Graylog Input（UDP 1514 / RawTCP 1517） |
| 归一化 | Graylog Pipeline 归一化规则链 + 日志契约 v1.0 + fixtures 回归基准 | 10/10 样例回归 PASS |
| AI 研判 | 三岗位机器人（pm / sec-eng / ops-eng）+ 只读工具网关 + 执行环 | 3 岗位在线，GLM 大脑直连 |
| 展示观测 | soc-bridge 内嵌 8 个页面 + Grafana 双看板 + 日志墙 + Graylog + LibreNMS | 9 处展示面实测全在线 |
| 运营数据 | 工单全生命周期数据与成效 KPI | 96 张工单闭环运营（见 7.3 节） |
| 文档体系 | 架构说明、全链路详解、资产台账、日志接入矩阵、故障分级、演进记录等 20+ 份 | 见附录 D |

### 1.4 项目组织与四岗位分工

团队按「一人一岗、四岗接力」组织，四个岗位分别对应系统中的一条责任线：

| 岗位 | 系统角色 | 核心职责 |
|---|---|---|
| 项目经理（PM） | 流程治理 + 系统 内「路由 / 复核 / 关单」岗位 | 分期实施计划与验收标准；风险台账；派工规则与跨域裁量；熔断转人工治理；复盘度量 |
| 网络安全工程师 | 安全设备与检测规则 + 系统 内「sec-eng」研判岗位 | WAF/防火墙部署与策略；日志归一化与事件规则设计；攻击工单定性与处置动作安全边界 |
| 运维工程师 | 基础设施与监控 + 系统 内「ops-eng」研判岗位 | 虚拟化/日志/监控三地基；五条采集通道；主机侧故障研判与 runbook 执行；兜底对账 |
| AI 应用开发工程师 | L4 AI 研判层设计与实现 | 多岗位派工架构；提示词体系与输出契约；只读工具网关；模型接入；代码级安全防线 |

## 2 总体架构

### 2.1 端到端一句话链路

设备日志经 syslog/SNMP 汇入 Graylog，归一化后被事件定义聚合成「一件事」，HTTP 推给 soc-bridge 建工单；AI 由三个岗位机器人分别领单研判，产出结构化动作或结论；需要改配置的动作进飞书卡片等人工批准；批准后由执行器按快照在目标设备上落地，结果回写工单并回执到群。

数据上行：L0 → L1 → L2 → L3 → L4 → L5；动作下行：L5 → L6 → L3（回写）→ L5（回执）→ L7（呈现）。

### 2.2 分层架构（L0–L7）

| 层 | 职责 | 关键组件 | 部署位置 | 输出/接口 |
|---|---|---|---|---|
| L0 基础设施 | 承载与身份底座 | PVE、DNS、邮件、日志、监控、WAF、防火墙 | .3 / .134 / .135 / .137 / .138 / .139 / .142 / .149 / .152 | 计算/存储/解析/网络 |
| L1 采集接入 | 把异构日志与指标收进来 | rsyslog、syslog-ng、nginx syslog、imfile、SNMP、node_exporter | 各被管设备 → .137 | UDP 1514、RawTCP 1517、SNMP 161、Prometheus |
| L2 归一聚合 | 字段统一、聚合成事件 | Graylog Pipeline、Stream security、事件定义、HTTP 通知 | .137 | POST /hook/graylog |
| L3 工单编排 | 建单、富化、派工、状态机、审计 | soc-bridge（纯标准库 HTTP + SQLite） | .138:8090 | REST + 网页 + 七阶段 trace |
| L4 AI 研判 | 领单、调工具、出结论/动作 | poller.mjs、agents/*.md、tools.py、GLM 云大模型 | .152（灰度并行期与 .113 双实例） | POST /api/turns/{id}/speak |
| L5 人工闸门 | 审批、驳回、关单、补充信息 | 飞书卡片、feishu_ws.py 长连接、outbox、升级提醒 | .138 + 飞书云 | 卡片回调 → /decide、/rejudge |
| L6 执行处置 | 按批准动作落地并判定成败 | soc_agent.py、waf_ctl.py、runbook.py、danger_scan.py、multi.py、hillstone.py | 执行发起端 → .139 / .135 / .138 / .134 等 | POST /api/tickets/{id}/execute |
| L7 展示观测 | 汇总、看板、逐条日志、轨迹 | Grafana、日志墙、soc-bridge 八页、sec-exporter、trace 表 | .138 | :3000 / :8088 / :8090 / :9201 |

### 2.3 平台组件清单

**自研服务（4 个，全部 systemd 常驻于 .138；AI 执行端常驻于 .152）：**

| 组件 | 主机:端口 | 职责 | 技术栈 |
|---|---|---|---|
| soc-bridge | .138:8090 | 工单中枢：接收事件建单、上下文富化、派工编排、状态机、审批闸门、审计轨迹、CMDB/成效/攻击态势等 8 个内嵌页面 | 纯 Python 标准库（ThreadingHTTPServer + SQLite + urllib），零第三方依赖 |
| feishu-ws | .138（出站长连接） | 飞书卡片推送与按钮回调：主动外连 open.feishu.cn 订阅 card.action.trigger，转本地 HTTP 调用 | Python + lark-oapi WebSocket |
| logwall | .138:8088 | 日志墙：逐条日志实时流、统计缓存、台账元信息 | 纯 Python 标准库 |
| sec-exporter | .138:9201 | 安全运营指标：OPNsense/山石 SNMP 探活（net_probe_*）+ Graylog API 汇总 | Python 标准库 + snmpwalk/snmpget |
| poller.mjs（执行端） | .152（Node 进程，单实例） | AI 班组主循环：三岗位 roleLoop 长轮询领单 + execLoop 执行环；GLM 大脑直连 | Node.js ESM |

**第三方平台组件：**

| 组件 | 版本 | 位置 | 用途 |
|---|---|---|---|
| Graylog OSS | 7.0.16 | .137:9000 | 日志接收、Pipeline 归一化、事件定义聚合、HTTP 通知 |
| OpenSearch | 2.19.4 | .137 | 日志存储与检索（gl-security 索引集，P1D 轮转保留 30 个） |
| MongoDB | 8.0.38 | .137 | Graylog 配置存储 |
| Prometheus | — | .138:9090 | 主机与探活指标抓取（6 台 node_exporter + sec-exporter） |
| Grafana | 13.3.1 | .138:3000 | 「安全运营指挥中心」等双看板 |
| LibreNMS | 26.11.0 | .138:80 | 网络设备 SNMP 纳管 |
| nginx + ModSecurity + OWASP CRS | 1.24 / 3.0.12 / 3.3.5（921 条规则） | .139 | WAF 防护与安全日志源，兼处置执行目标 |
| OPNsense | 26.7 / FreeBSD 15.1 | .142 | 防火墙（filterlog 源、SNMP 指标源） |
| 山石 SG-6000-WV02 | StoneOS 5.5R12 / WAF 4.2 | .149 | 虚拟 WAF 日志源 |
| Proxmox VE | 9.2.2 / Debian 13 | .3 | 虚拟化宿主 + 内网 NTP 授时（chrony stratum 2） |
| BIND9 / postfix+dovecot | Ubuntu 24.04.5 | .134 / .135 | DNS 服务 / 邮件服务（系统日志源与 runbook 目标机） |

### 2.4 端到端链路时序

**链路 A：WAF 高频拦截 → 封禁生效（18 步全链路）**

| # | 环节 | 模块 | 输入 → 输出 | 技术/配置 |
|---|---|---|---|---|
| 1 | 产生日志 | nginx + ModSecurity | 请求 → access/error/audit | syslog UDP 1514、RawTCP 1517 |
| 2 | 归一化 | Pipeline 01 | 原始文本 → log_type=waf_access + 五元组 | Graylog 规则语言（无 if/else） |
| 3 | 聚合 | sec-01 事件定义 | 5min count>20 → event | aggregation-v1，execute_every_ms=300000 |
| 4 | 通知 | http-notification | event → POST /hook/graylog | 唯一通知绑定全部定义，回读校验 |
| 5 | 建单 | h_hook → create_ticket | event → tickets(new) | 维护窗口、收敛键、拆单提级 |
| 6 | 派工 | seed_turns | 工单 → turns(seq1 spoken, seq2 pending) | route_by_rule：sec-* → sec-eng |
| 7 | 富化 | _enrich_async → enrich | 工单 → ctx + summary + related | Graylog gl_search，窗口 5min |
| 8 | 通知人 | notify_new → feishu_send | 工单 → 群卡片「研判中」 | build_card，失败进 outbox |
| 9 | 领取 | roleLoop(sec-eng) → claim_turn | 长轮询 → turn 租约 90s | BEGIN IMMEDIATE，max_parallel=3 |
| 10 | 研判 | handleTurn → 云 LLM | 工单+ctx → JSON 结论 | 可调只读工具交叉验证 |
| 11 | 发言 | /api/turns/{id}/speak | JSON → turns(payload) | 幂等，_advance_turn |
| 12 | 落库 | _worker_to_result → submit_result | payload → need_approval + action_json | normalize_action：动作白名单 + TTL + IP |
| 13 | 审批卡 | notify_approval → build_card | 工单 → 三按钮卡片 | 失败重试 + outbox |
| 14 | 人工批准 | feishu_ws 回调 → /decide | 点击 → approved + approved_action 快照 | 幂等、反向改写保护、审批令牌 |
| 15 | 执行 | execLoop → soc_agent act | 工单 → waf_ctl 命令 | 闸门：severity + confirmed_at |
| 16 | 落地 | waf_ctl.py（.139） | 命令 → nginx deny + reload | 校验→写→nginx -t→reload→失败还原 |
| 17 | 回写 | POST /execute → submit_execute | 日志 → executed/exec_failed + exec_log | judge() 判定，可自动回滚 |
| 18 | 回执 | notify_exec_result + announce_decision | 结果 → 卡片更新 + 群回复 | 七阶段 trace 收尾 |

**链路 B：常驻服务被停 → 诊断 / 转人工（与链路 A 的差异点）**

| # | 环节 | 差异点 |
|---|---|---|
| 1 | systemd 写 Stopped <unit>.service | rsyslog UDP 1514 转发；退出码 0，「失败」类定义抓不到 |
| 2 | Pipeline 08 | log_type=system、event_category=host、device=source |
| 3 | service-01 事件定义 | 不设单元白名单：Stopped <unit>.service 本身即判据；排除 target/user@/soc-bridge 自身 |
| 4 | 建单派工 | route_by_rule → ops-eng |
| 5 | 研判 | 先查「现在」三态：active=1 已自愈 / failed=1 崩溃 / inactive=1 人为停止 |
| 6 | 提案 | 主机侧无枚举动作，只能提 runbook（只读诊断在前、写操作放尾、必有 verify） |
| 7 | 复核 | needs_review=true → pm 复核；两轮不收敛 → escalate 熔断 |
| 8 | 转人工 | submit_result 落 advised，卡片出现输入框，系统补发权威提醒 |
| 9 | 人工补充 | 表单 → /rejudge → human turn + 新 worker turn（每单上限 5 次，不占 AI 熔断额度） |
| 10 | 批准执行 | normalize_plan（RUNBOOK_HOSTS、逐条 danger_scan、sha256 固化）→ 人工批准 → runbook.run_plan |
| 11 | 结果 | 逐步 judge + verify；失败即停不自动回滚；executed/exec_failed 回写并回执 |

### 2.5 平台界面实拍

以下截图摄于生产环境（实测 2026-12-01 14:52，1920×1200 无头浏览器抓取）：

![全景大屏](images/board.png)

图 1 AI 全景处置大屏（:8090/board）：顶部 AI 班组条（天工/开物/格物三机器人在线与在办轮次）、左侧七阶段流水线计数、中部在途工单流与实时轨迹、右侧健康四灯与近 60 分钟动作量、底部焦点工单七阶段步进轨迹。

![CMDB 一屏](images/cmdb.png)

图 2 CMDB 一屏化与依赖拓扑（:8090/cmdb）：14 项资产三维覆盖（指标覆盖/台账在管/日志接入）、平台/服务/边界三列 SVG 依赖拓扑、失联资产描红。

![工单在途视图](images/tickets.png)

图 3 工单中心在途视图（:8090/tickets）：默认「在途」筛选、状态分布堆叠条、summary 一句话摘要。
