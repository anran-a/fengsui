## 5 技术实现详述

### 5.1 L1 日志采集接入（五通道）

**设计原则：按端口分流而不是按内容猜。** 三个理由：协议不同是硬约束（设备只支持 UDP 时没有二选一）；解析路径不同是可靠性要求（Pipeline 按 input 分流是精确匹配）；扩展不碰存量（新设备开新端口，存量规则零改动）。

| 通道 | 来源 | 采集方式 | 实现要点与踩坑 |
|---|---|---|---|
| ① UDP 1514（防火墙） | .142 OPNsense | syslog-ng 远程日志 | OPNsense 26.x 用 syslog-ng 新 MVC 结构，旧 `<remoteserver>` 不存在；走 API `POST /api/syslog/settings/set` 写入 + `configctl template reload` 才生效 |
| ② UDP 1514（山石） | .147/.149 | 设备侧 syslog 外发 | 报文头第二字段是「序列号(vsys)」不是主机名，Graylog 查表 hs-devices 还原设备名；.149 的 syslog 必须绑定虚拟路由器 trust-vr，否则 Bindtype=Invalid 静默丢包；新增山石设备只需查表 CSV 加一行，60s 自动生效 |
| ③ UDP 1514（nginx） | .139 WAF | nginx 原生 syslog | nginx 原生 syslog 只支持 UDP；日志改单行 JSON 格式（log_format grayjson escape=json）；tag 只允许字母数字下划线（waf_access），连字符会让 nginx -t 报 emerg |
| ④ RawTCP 1517（审计） | .139 ModSecurity | rsyslog imfile 读文件 | 默认审计日志是多行格式，逐行读会拆碎；先改 `SecAuditLogFormat JSON` 单行化；Graylog 7 的 SyslogTCPInput 收包不解析（抓包确认报文已到网卡），必须用 RawTCPInput |
| ⑤ UDP 1514（系统日志） | 五台 Linux | rsyslog 标准转发 | 只转 auth/authpriv、daemon、cron、kern.warning 及以上、local0/1；.137 自身绝不转发（防日志回环自激）；journald 机器需开 ForwardToSyslog=yes |

指标三路与统一底座：设备 SNMP v2c（.142 装不了插件改用系统自带 bsnmpd）、主机 node_exporter 9100（Prometheus 抓取）、安全运营指标 sec-exporter 9201。时区/NTP 统一 Asia/Shanghai、指向 .3；.149 时区仍为 GMT，已把设备时钟对齐本地时间保时间戳正确，**时区修正前禁止启用 NTP**（否则日志整体偏移 8 小时）。

三个已知能力边界（不是配置错误，改配置解决不了）：.142 单网卡无 WAN，filterlog 只能看到发给自己的流量（block 大多是 DHCP 广播）；内核 segfault 是 KERN_INFO，不在 rsyslog kern.warning 转发级别内，server-06 因此改为匹配 systemd-coredump 的 dumped core；防火墙/WAF 只在有流量时产日志，「没日志」≠「设备挂了」（存活判定改走 TCP 探活，见 3.7 节）。

### 5.2 L2 归一化与日志契约

**规则链结构**（Graylog Pipeline，一条规则一个 Pipeline，全部挂 security Stream，ALWAYS_MATCH catch-all → 索引集 gl-security，P1D 轮转保留 30 个 ≈30 天）：

| 规则 | 作用 |
|---|---|
| 00 丢弃回环噪声 | .142 把「发往 Graylog 的 syslog」又记一条 filterlog pass 的自激噪声（三特征匹配：,match,pass, + 目的 .137 + 端口 1514）——不丢会污染计数 |
| 01/01b filterlog 归一化 | 23 列 CSV 按**协议文本位置**定位（不固定下标，IPv4/IPv6、TCP/UDP 都能取到五元组）；block/reject → severity=5 |
| 02/02b/05 waf_access 归一化 | 单行 JSON 提取；http_status≥400 → action=block、severity=4；正常访问兜底补 action=allow（!has_field） |
| 03 waf_error 归一化 | 从 nginx error 文本抠 [client]/[id "949110"]/[severity]/[uri] |
| 04 modsec_audit 归一化 | RawTCP 1517 的审计 JSON，取 client_ip |
| 08 system 归一化 | 系统日志：log_type=system、event_category=host、device=source |
| 10/10b 山石通用归一化 | hs-devices 查表还原设备名；serial/vsys/logid 单独成字段；设备 IP 记 device_ip 不写 src_ip |
| 11/11b/11c 山石威胁归一化 | threat_name / severity / attacker / victim 提取 |

**日志契约 v1.0（L2 接口定义，一等公民）**：判据（rules.yaml）、事件定义、卡片、AI 研判上下文全部只依赖契约字段，不依赖任何解析实现——解析可按源插拔（pipeline/Vector/设备直出）。必备字段：log_type（枚举，新值必须先入册）、device（lookup 还原可读名）、message（原文恒定不变）、src_ip/dst_ip（伪造源不写，避免污染聚合）、action（block/allow/pass）、severity（1~5 业务翻译）、level（syslog PRI，解析层不得改写）、norm_ver（产出该消息的解析规则标记，v1.2 起填充率监测靠它）。两条硬纪律：severity 是业务翻译不是日志级别（同一语义全源同一值）；level 不进检测判据（实证 level≤3 的 system 日志 393 条/天几乎全是守护进程例行噪声）。

**本环境 Graylog 7.0.16 的四个坑（踩过并固化）**：一个 Pipeline 多条规则只有第一条生效 → 一规则一 Pipeline；规则语言无 if/else → 条件写 when、分支拆规则 + !has_field() 兜底；服务端用源码里 rule "名字" 覆盖请求 title → 两者强制一致，PUT 撞 title 唯一索引 → 一律先删后建；parse_json() 返回 Collection 不能字符串下标取值 → 字段提取一律 regex()。另：Pipeline 配好空转时重启 graylog-server 重建解析缓存是排查快刀。

**解析层回归与监测（v1.2）**：fixtures 基准 = 每源 3 条真实报文 + 期望契约字段，fixture_check.py 可随时对现网做回归（含 Graylog 升级后），实测 10/10 PASS；桥内 logtype_watch 常设线程按 sources.yaml 逐源监测契约字段填充率（interval 120s / window 600s / 样本 <5 不判 / 缺失比例 >0.5 判违约 / 关单后 30 分钟内不重开），「有消息但字段缺失」分钟级建 server-10 虚拟单，单据自带 log_type 与缺失字段清单，直接定位坏在哪层解析——只测填充率不测量归零（稀疏源 24h 0 条是常态，实证量告警会误报）。

### 5.3 事件聚合：rules.yaml 单一事实源与部署链

**演进动机**：v1.0 检测语义硬编码在三个部署脚本的 DEFS 列表里、干跑判据另存一处——同一份 query 存在于 4 个地方，手工抄写必然漂移；「先算量再建定义」的纪律靠人记。v1.1 起全部收编到 `ops/rules.yaml` 一份文件：干跑（dryrun.py）、部署（gen_defs.py）、桥侧路由（bridge_routing.json，随 _deploy_soc.py 下发）同源派生，改规则 = 改这里，diff 即审计。

**规则清单（12 条现役 + 2 条干跑对照 + 3 条桥内虚拟）**：

| ID | 语义 | 查询要点 | 阈值/窗口 | priority | 路由 |
|---|---|---|---|---|---|
| sec-01 | WAF 同源高频拦截 | waf_access AND http_status:>=400 | >20 / 5min，按 src_ip | 3 | sec-eng |
| sec-02 | 防火墙同源高频拒绝 | filterlog AND action:block（排除 DHCP 广播 0.0.0.0） | >20 / 5min | 3 | sec-eng |
| sec-03 | WAF 严重规则命中 | waf_error AND rule_id:949110（CRS 入站异常分超限，单条即攻击链成立） | >0 / 5min | 4 | sec-eng |
| sec-04 | WAF 服务端错误激增 | waf_access AND http_status:>=500 | >5 / 5min | 2 | sec-eng |
| sec-05 | 山石威胁日志 | hillstone_threat | >0 / 5min，**按 threat_name 分组** | 3 | sec-eng |
| server-01~06 | 服务启动失败 / OOM / 磁盘满 / 崩溃循环 / IO 错误 / coredump | log_type:system + message 特征 | 各类，grace 0~30min | 2~5 | ops-eng |
| service-01 | 常驻服务被停止 | Stopped + systemd，排除 target/user@/soc-bridge 自身；**不设单元白名单**（白名单是穷举，服务是长出来的） | 60s 执行 + 2min 窗口 + 120s grace（低延迟取舍） | 3 | ops-eng |
| dry-a / dry-b | 干跑对照（永不部署） | 普通 systemd 消息 / 单元正常停止 | 实测 7123 / 2239 条/天——99.7% 占窗，**用数字证明禁止建** | — | — |
| server-08/09 | 桥内探活虚拟单 | 设备失联（TCP）/ 探活采集异常 | 不经 Graylog | — | ops-eng |
| server-10 | 日志契约字段异常 | logtype_watch 填充率违约 | 不经 Graylog | — | ops-eng |

**关键取舍（OSS 能力边界的补偿）**：execute_every_ms == search_within_ms 实现「同源每窗口只出一条」（OSS 的 template provider 解析不出 ${event.*}，事件 key 恒为 null，无法用 key 去重）；无 cardinality 序列处理器，「同源多规则命中」「端口扫描基数」做不了，sec-03 从「多规则命中」退化为「严重规则命中」；sec-05 不能按 src_ip 分组（Land Attack 等伪造源攻击无 src_ip，无分组桶则永不触发）。

**部署链与闸门**：`dryrun.py --range 86400` 先算 24h 量（结果落 dryrun_results/）；`gen_defs.py --verify` 与线上逐字段 diff（一致则零写操作）；正式部署对「有实际变更」的规则强制检查干跑记录（7 天内、非截断、非禁止档），不过闸门直接拒绝部署。v1.1 上线时等价性校验 12/12 空 diff（Graylog 当天零写操作），路由 parity 回归测试（13 标题 × 内建镜像/生成文件双配置 + fp 新旧位置兼容，双解释器）全部一致；通知绑定回读 12/12 OK——没绑上等于事件不进桥接，不建单、不推飞书。

### 5.4 L3 soc-bridge 工单中枢

**技术选型**：纯 Python 标准库（ThreadingHTTPServer + sqlite3 + urllib），零第三方依赖——目标机不能 pip install 是硬约束。单文件约 7870 行，ROUTES 表做正则路由，Handler 只做 HTTP 适配，业务函数独立；页面为内嵌 HTML 常量（v1.3 后已到舒适区边缘，再扩应考虑静态资源拆分）。配置 `/opt/soc-bridge/config.json`，数据 `/opt/soc-bridge/soc.db`。

**数据模型（5 张表）**：

| 表 | 作用 | 关键字段 |
|---|---|---|
| tickets | 工单主表，唯一状态真相 | status、priority、def_title、ctx、result、action_json、approved_action、decision、corr_key、recur_count |
| turns | 派工/发言流水（谁派给谁、说了什么） | round、seq、role(router/worker/closer/reviewer/human)、assignee、holder、lease_until、payload |
| trace | 七阶段结构化轨迹 | stage、actor、status、dur_ms |
| feishu_outbox | 推送失败重试队列（落表重启可续） | kind、payload、tries、max_tries、next_at、state |
| agents | 岗位注册表（派工选人唯一合法来源） | role、handles、actions、heartbeat_at、in_flight |

边界纪律：turns 只回答「谁说了什么」，状态推进一律只写 tickets 且必须经 submit_result() 收口。

**建单流程（POST /hook/graylog → create_ticket）**：解析事件定义（def_title 缺失时反查 Graylog，HTTP 通知体常不带 title）→ 维护窗口检查（命中则 202 抑制只写 trace）→ 收敛键判定（归并或拆单提级，见 4.4）→ INSERT tickets(status=new) + trace(ingest) → seed_turns 挂派工链（失败不连累建单）→ 异步富化。

**上下文富化（enrich）**：建单后异步反查 Graylog 窗口日志（5min），聚合每个 src_ip 命中数、内网/外部属性、台账名、log_types/actions/http_status 分布、8 条样本日志（每条截 300 字符），补 related（同 IP 在途单 + 7 天历史）写回 ctx——Graylog 事件体不带 src_ip，AI 判不了谁在打，这一步是「为什么需要工单中枢层」的直接论据。两个细节决定可用性：富化必须异步（不拖慢建单），但卡片必须在富化后才推（否则卡片上是「富化中…」）；定义反查失败时 query 回退 * 会拉进海量无关日志，对策是按标题前缀收窄查询并在摘要标注「⚠️ 泛查询上下文」。富化层也是未来接威胁情报的预留口子。

**桥侧路由同源（v1.1）**：load_conf() 合并 bridge_routing.json 进 CONF["routing"]；判类收编 def_kind() 一处查表（原 5 处 startswith 前缀判断全部消除）；内建 DEFAULT_ROUTING 兜底镜像（生成文件缺失时行为与 v1.0 逐字一致，parity 测试专盯这条缝）；fp_patterns 新旧双位置兼容。

### 5.5 L4 AI 研判（poller + 三岗位 + 工具网关）

**进程结构**（poller.mjs，Node ESM，单实例）：三个 roleLoop（pm / sec-eng / ops-eng）各自长轮询领单 + 一个 execLoop 执行环；每轮心跳 POST /api/agents/{name}/heartbeat 维护注册表。大脑后端经 LLM_BACKEND 切换：当前 openai 兼容直连 GLM（glm-5.3-flash，凭据独立 env 文件权限 600）；切换/回退有 references 固化流程。

**单次研判流程（handleTurn）**：取工单全量（含 ctx、prior）→ pm 复核场景走 sanitizeForReview（删 ctx、action_json、命令步骤只留结论摘要——云端 WAF 会把 journalctl/sudo 等运维词汇当攻击特征拦 403，曾致复核 3 次全灭）→ 从 prior 抽 role='human' 的人工补充渲染为「请优先结合」（熔断后把人拉回环内的唯一通道）→ 按 turn.role 选岗位提示词场景（agents/*.md：pm.dispatch 路由 / pm.fp_verify 误报验证 / pm.review 复核；sec-eng 定性+白名单动作；ops-eng 三态判定+runbook 提案）→ askLLM 最多 4 步工具环、总预算 25 秒 → 要求只输出一个 JSON 对象（speech + verdict/action_type/target/params/severity/confidence/reason/needs_review）→ 任何工具阶段异常降级为纯文本 JSON 调用，不允许拖垮研判。

**只读工具网关（tools.py，子进程调用）**：

| 工具 | 用途 | 后端 |
|---|---|---|
| waf_blacklist_state | 该 IP 是否已在黑名单/观察名单 | SSH .139 读配置与 observe.json |
| logs_http_status | 同源 N 小时 HTTP 状态分布，判是否打穿 | Graylog REST |
| host_service_state | 某 unit 当前三态（active/failed/inactive） | Prometheus |
| fw_session_lookup | 山石会话/策略命中（PTY） | **已随 fw-02 退役下线**（schema 摘除、handler 保留） |

工具纪律：参数只许 IP/主机/单元/小时数；输出截断 2KB；失败返回 ok:false。

**三重硬防线（在代码里，不在提示词里）**：内网地址不得封禁（目标命中 PRIVATE 正则 → 自动降级 waf_observe 并交复核）；严重度不得留空（fillSeverity 按动作补：block*/runbook=high、observe/unblock=medium）；高危必须二次确认（执行环只放行 low/medium 或 confirmed_at 有值）。

**灰度接管现状（实测 2026-12-01）**：.152 poller 常驻运行（三岗位在线、GLM 大脑），SOC_EXEC=0——研判领单已由 .152 承接，处置执行环仍在原实例侧，属灰度并行期的刻意状态。转正路径 = SOC_EXEC=1 重启 → 稳定后停旧实例（验证 `ss -tn sport=:8090` 连接来源无旧 IP 才算停实，口头确认不算）；回滚 = 旧实例重启 poller 即回到原承接。兜底双保险：8 个 automation 定时派工（常年 204 属正常）+ 30 分钟周期看门狗（进程自愈 + LLM 端点探测失败即通知）。

### 5.6 L5 人工闸门（飞书长连接）

feishu_ws.py 用 lark_oapi WebSocket 客户端主动外连 open.feishu.cn 订阅 card.action.trigger——内网无需公网 IP 与端口映射；按钮事件转成对 127.0.0.1:8090 的本地 HTTP 调用（h_feishu_cb 保留 HTTP 直回调模式备份）。卡片渲染与业务状态解耦：build_card（sec-* 单）与 build_server_card（server-*/service-* 单）与网页详情页分支三处独立渲染，改任何一处必须三处同步核对（高危「确认执行」按钮曾只存在于其中一处导致死等，2026-11-30 修复并 E2E 验证）。推送失败统一落 outbox。审批类接口另需 X-Approval-Token（见 4.6）。

### 5.7 L6 执行处置（快 / 慢车道）

**快车道（WAF 封禁，7 步）**：取工单（要求 status ∈ approved|executing）→ resolve_action 只认 approved_action 快照不猜自由文本 → 闸门（severity + confirmed_at）→ build_cmd 组命令 → paramiko SSH 到 .139 执行 waf_ctl.py：参数校验 → 写 ip_blacklist.conf → nginx -t → 通过才 reload，失败自动还原 .bak（--dry-run 不落盘）→ judge 判定（输出含「拒绝/非法/未知动作」判失败；否则看「nginx -t 通过」）→ 封禁类失败且输出有明确失败信号时自动回滚（避免误撤正确处置）→ 带令牌回写。边界规则：内网地址不得封禁（执行端同样校验）；封网段有掩码下限（默认拒绝 /16 及更大）；所有变更带 ticket/expires/reason，可 diff、可审计、可回滚。nginx deny 写 server 级 include（http 级不继承）——快车道的事务性保护（nginx -t 失败自动还原）是选 nginx 而非 iptables 的直接原因。

**慢车道（runbook，8 步）**：plan 必须自带 target_host 且在 RUNBOOK_HOSTS 白名单 → verify_sha：规范化 JSON（ensure_ascii=False, sort_keys=True, separators=(",",":")）的 sha256 必须与审批固化值一致（normalize 与固化必须用完全相同的序列化，否则永远对不上）→ steps 非空；含写操作必须有 verify（否则「返回 0」会被当成「目标达成」）→ 逐步 danger_scan 扫描 → Device.run()（Linux 走 SSH；山石走 PTY 会话，判定看 ^-----/unrecognized/incomplete command）→ judge（Linux 看 rc + 错误字样 + expect）→ **失败即停**，记录 failed_at / not_run，不自动回滚（回滚命令本身也可能失败，盲目回滚更糟，现场记录交人判断）→ 全部 steps 通过后跑 verify，任何一条不过即失败。

**命令闸门 danger_scan 判定顺序**：空/超长/命令替换 → 黑名单（shutdown/reboot、ip link 等网络类）→ 白名单 → 关键服务保护 → 重定向闸（白名单外命令只许 >/dev/null，否则 last > /var/www/x.php 可以落 payload）。approved=True（人工已批）只放宽「白名单外且不在 WRITE_CAPABLE（约 200 个可执行名）里」的取证命令；破坏性黑名单、命令替换、关键服务保护、山石 CLI 限制不因审批放宽。

### 5.8 L7 展示观测

**trace 为什么单独建表**：journal 格式不稳、无法按工单聚合、前端消费不了；只靠 status 画不出「谁在哪一步做了什么」。页面实现为 soc_bridge.py 内嵌 HTML 常量（八页清单见 3.6 节），原型与设计令牌在 ops/ui_v15/（改版式从原型改再嵌入）；SOC_CONF 环境变量支持本地副本实例联调（DB 快照 + 飞书关断），生产只部署一次。Grafana「安全运营指挥中心」21 面板 stat 用 24h 窗口（内网 1h 样本常为 0，卡片会看着像坏了）；日志墙独立成服务是因为 Grafana 无可用日志数据源。

### 5.9 sec-exporter 探活与指标

自研约 400 行（替代装不上的 snmp_exporter）：OPNsense bsnmpd 与两台山石 SNMP v2c 探活（community 仅允许 .138 查询）+ Graylog REST 汇总，暴露 :9201/metrics 的 net_probe_* 指标；读取 topology.yaml（TOPOLOGY_FILE）作为探活基线，改拓扑后重启服务并验证 net_probe_config_loaded=1；采集失败输出 sec_exporter_up=0（监控自身故障可见）。告警只认 net_probe_up_any（任一端口通即在线）——单端口指标会因服务调整误报（如 .142 关掉 WebGUI 80 端口并不代表设备故障）。

### 5.10 部署链路与变更纪律

**统一部署入口 ops/_deploy_soc.py**：远端自动备份（soc_bridge.py.bak-时间戳）→ FILES 清单下发（含 bridge_routing.json）→ py_compile 语法闸 → systemctl restart → 验证 battery（/health、outbox by_state 无积压、鉴权双探 401/404 精确命中、页面 200、md5 双端一致）→ 维护窗口自动收紧。任何写操作先报用户批准；改动一律打在工作区副本，与生产 md5 一致才允许以此部署。

**E2E 验证**：审批卡强闸测试（建单→认领→runbook 回写→approve→断言卡片与详情页双「确认执行」按钮→decide(close) 对 approved 单 400 正确拒绝，测试单留 approved 态收尾）；路由/派工测试用假定义 ID 造单（标题回退取 message 冒号前段），trace 验证「Router 派工」字样，事后干净关单。

**回滚**：桥 = 最近 bak 自动还原 + restart（全部改动在单文件内，无 schema 变更）；规则 = gen_defs 幂等重部署或 archive 内旧脚本原样可跑；路由 = 删 bridge_routing.json 重启回 v1.0 内建镜像。

## 6 安全设计

### 6.1 鉴权与令牌体系

| 令牌 | 保护范围 | 语义 |
|---|---|---|
| X-Agent-Token | 全部写接口（claim/result/decide/execute/notify/speak 等） | Agent/执行器身份；配置于 config.json，新 poller 实例零配置改动接入 |
| X-Approval-Token | decide / rejudge / followup / notify 四个审批类接口（2026-11-30 加固） | 人工审批链路防伪造回调 |
| MCP 只读语义 | 对话内 AI（soc/prom/graylog 三个 stdio MCP server） | SOC_MCP_ALLOW_WRITE=0 默认只读——「对话里的 AI」能看不能改，「执行器的 AI」才能写 |

两套令牌是两种语义而非一套：写权限按「身份 × 环节」最小化，任何单一凭证泄露都不等于全链路失守。

### 6.2 AI 行为约束（六道闸门）

| # | 闸门 | 位置 | 拦截的问题 |
|---|---|---|---|
| 1 | 动作枚举白名单 + normalize 强校验 | 服务端 submit_result | AI 自由文本编造动作 |
| 2 | 审批快照 approved_action | decide | 批准后换动作 |
| 3 | plan sha256 固化 | 执行前复核 | 批准后改 runbook 一个字 |
| 4 | danger_scan（黑名单/白名单/关键服务/重定向闸）+ 主机白名单 RUNBOOK_HOSTS | 执行端逐条 | 危险命令、打错主机、落 payload |
| 5 | PRIVATE 正则 + 掩码下限 + severity 闸门 + confirmed_at | poller + 执行环 | 误封内网、封整片网段、高危单步执行 |
| 6 | 执行结果只能带 X-Agent-Token 写入；不重试、不自动回滚（快车道例外见 5.7） | 回写口 | AI 自报成功 |

### 6.3 审计与回放

三路证据链：turns.payload/speech（谁派给谁、说了什么）+ trace 七阶段（每步谁做的、多久、成败）+ exec_log（执行原文输出）。任何一张工单可完整回放全过程；批量操作（如老单清理）逐张带实测证据备注关单，服务仍停着的单不假闭环。

### 6.4 已知风险与整改状态（如实披露）

| # | 风险 | 现状 |
|---|---|---|
| 1 | .138 soc-bridge 单点（挂了不建单不审批） | 未做 HA；变更走备份自动还原 |
| 2 | .137 Graylog 单点（日志进不来 = 全链路失明） | 未做副本；探活虚拟单 server-09 覆盖「监控瞎了」场景 |
| 3 | 设备沉默不可见 | TCP 探活已上线（server-08）；Prometheus 侧告警通知通道未建 |
| 4 | 维护窗口抑制不补投 | 已知短板，考虑落 outbox 待补投（未拍板） |
| 5 | 云端 WAF 误拦运维词汇 | sanitizeForReview 缓解 |
| 6 | runbook 自由文本风险 | 三重闸门 + danger_scan 单点；ip link 前缀匹配有既有隐患 |
| 7 | 无批准有效期 | 批了不执行停在 approved，仅靠 escalate 提醒 |
| 8 | SSE 语义近似 | sec-01 是「所有 4xx 计数」非严格单源（OSS 无 cardinality，已知） |
| 9 | 部分主机弱口令、Prometheus/node_exporter 绑 0.0.0.0 无认证 | 内网训练环境已知风险，整改列入安全治理项（凭据与整改细节由内部文档管理） |
| 10 | poller 单实例约束 | 租约保护防双领，多实例会重复调 LLM，需人工保证 |
| 11 | .149 时区 GMT | 修正前禁用 NTP（日志会偏移 8 小时） |
| 12 | waf_rate_limit 注册未启用 | 需先在 nginx http 级预置 limit_req zone |

## 7 项目进展与实测成效

### 7.1 建设时间线

| 日期 | 里程碑 |
|---|---|
| 2026-11-24 | 项目启动：Graylog 从 inputs=0 起步，当日完成五通道接入、8 条归一化 Pipeline、首批事件定义与触发实测；资产台账成文 |
| 2026-11-25 | 山石防火墙接入（SNMP/syslog/NTP/时区）；故障等级划分成文；干跑对照实测（两条查询噪声差 3600 倍） |
| 2026-11-26 | 山石虚拟 WAF .149 接入；整体架构说明成文；server-06/探活指标上线；全链路工单闭环运行 |
| 2026-11-27 | 边界拓扑改造（山石串入转发路径）；AI 执行主机 .152 就位；拓扑唯一事实源 topology.yaml 建立并全量取证 |
| 2026-11-30 | 四接口加审批令牌；卡单自愈 analyze_stale_sweep 上线（即清 7 张）；高危二次确认死结修复；GLM 大脑切换并灰度接管启动（.152 与原实例并行领单）；边界防火墙退役；v1.1 rules.yaml 单源上线（等价性 12/12 空 diff，Graylog 零写操作） |
| 2026-12-01 | v1.2 日志契约框架上线（fixtures 回归 10/10、logtype_watch 常设监测）；v1.3-UI 展示层改版上线（详情页研判卡/班组条/CMDB 拓扑/四新页），E2E 全过 |

### 7.2 版本演进（详见技术方案演进.md，唯一事实源）

| 版本 | 日期 | 内容 | 验证证据（摘） |
|---|---|---|---|
| v1.0 | 2026-11-26 | 标题前缀路由 + 三脚本硬编码部署 | 全链路闭环可用，但 query 存在 4 处会漂移 |
| v1.1 | 2026-12-01 | rules.yaml 单一事实源 + 生成式部署 + 桥内 def_kind 收编 | --verify 12/12 空 diff；干跑对照 7123/2239 条/天；路由 parity 13 标题双配置全过；E2E 三张测试单路由证据 |
| v1.2 | 2026-12-01 | 日志契约成文 + 源注册表 + fixtures 回归 + logtype_watch 监测 | fixtures 10/10 PASS；watch 干跑零误报零建单；部署后 journal 无 ERR |
| v1.3（UI） | 2026-12-01 | 详情页研判卡+trace+执行轮次、班组条、CMDB 一屏化+SVG 拓扑、在途视图、/agents /review /attack /cycle 四新页 | 7 页全 200；鉴权双探精确命中；md5 双端一致；E2E 审批卡过闸 |

### 7.3 实测运营数据（2026-12-01 14:50，生产 API）

| 指标 | 实测值 | 说明 |
|---|---|---|
| 工单总量 | 96 张 | closed 91 / advised 2 / rejected 3，无卡单积压 |
| 自动闭环 | 86 张（占已关单 94.5%） | 误报复核自动关单 + 自愈复核关单 |
| 人工关单 / 驳回 | 5 张 / 3 张 | 人工介入集中在高危与主机侧处置单 |
| MTTA（建单→首个 AI 研判） | 7.9 分钟（84 单样本） | /review 口径内联标注 |
| MTTR（研判闭环时长） | 36.2 分钟（16 单样本） | 同上 |
| 执行动作 | 9 次：成功 8 / 失败 1 | 失败单如实回写 exec_failed 交人判断 |
| 研判 severity 分布 | high 4 / medium 10 / low 21 | 高危单全部走二次确认 |
| 事件级 priority 分布 | P2 21 张 / P3 71 张 / P4 4 张 | OOM/磁盘满类 P2 为主 |
| AI 班组在线 | 3 岗位全在线（pm/sec-eng/ops-eng） | 心跳正常，GLM 大脑直连 |
| 推送通道 | 飞书正常，outbox 无积压 | by_state 全 sent |

链路时效（设计验收口径）：建单→派工→研判分钟级；批准后执行依赖执行端在线。老单清理专项（11-30）：created 20 / closed 41，含批量核实关闭历史遗留单。

### 7.4 遗留事项与演进规划

| 事项 | 类型 | 触发条件 / 说明 |
|---|---|---|
| .152 执行环转正（SOC_EXEC=1） | 运营决策 | 灰度稳定后转正并停旧实例；回滚路径已固化 |
| 奇安信 WAF（192.168.5.2）日志接入 | 覆盖缺口 | 边界链路重构后新设备日志未接入，sec-* 判哑火前须先排除 |
| Prometheus 告警通知通道 | 监控缺口 | net_probe 数据已有，缺 rule_files/alertmanager |
| 漂移周检（dryrun --diff 基线对比） | backlog | 量归零类漂移的常设检测 |
| pipeline 健壮性修版 | backlog | parse_json 化 / 01 拆 v4v6 / severity 口径统一 / 02b 数值化 / 10c 修 .149 event_category |
| AI 三形态（新格式引导/残桶分诊/模板级 AI） | 已论证、暂缓 | 2026-12-01 评审决定后续再议 |
| 事件定义 priority 7 条复核建议与卡片配色单调化 | 待批 | 改动影响卡片配色与排序，需拍板后统一调 |
| Vector 前置归一化影子（v1.4 候选） | 架构演进 | rsyslog tee 双发设备侧零改动；影子流验证后按源切换 |
| 设备侧规划 | 覆盖扩展 | net_heartbeat、syslog over TLS 6514、维护窗口补投、waf_rate_limit 启用 |
| .152 网络静态化 | 整改 | 仍 DHCP，与基线网关/DNS 不一致，待整改 |

## 附录 A · HTTP API 一览（soc-bridge :8090）

| 分组 | 路径 | 说明 |
|---|---|---|
| 事件入口 | POST /hook/graylog | Graylog 通知 → 建单（收敛键/维护窗口） |
| 页面 | / 、/tickets、/t/{id}、/board、/cmdb、/agents、/review、/attack、/cycle | 八页 + 轮播壳 |
| 只读 API | GET /health、/api/tickets、/api/tickets/{id}、/api/tickets/{id}/card、/api/summary、/api/actions、/api/outbox、/api/board、/api/cmdb、/api/agents、/api/turns、/api/review、/api/attack、/metrics | 查询与看板数据 |
| 写操作（X-Agent-Token） | POST /api/tickets/{id}/claim、/result、/decide、/rejudge、/execute、/notify | 领取/回写/决策/执行/通知 |
| 审批类（另需 X-Approval-Token） | decide / rejudge / followup / notify | 人工闸门链路 |
| 派工管道 | GET /api/dispatch/next?agent=X&wait=15、POST /api/turns/{id}/speak、POST /api/agents/{name}/heartbeat | 长轮询 + 租约 + 心跳 |
| 运维 | GET/POST /api/reconcile、/api/escalate | 对账、催办 |
| 飞书 | POST /feishu/callback | HTTP 回调备份模式 |

## 附录 B · 配置与文件清单（要点）

| 路径 | 内容 |
|---|---|
| /opt/soc-bridge/config.json | 端口/DB/Graylog 凭据/飞书应用/agent.token/router 开关/assets 台账（改键先备份，重启生效） |
| /opt/soc-bridge/soc.db | 工单库（tickets/turns/trace/feishu_outbox/agents 五表；备份点） |
| /opt/soc-bridge/bridge_routing.json | gen_defs.py 生成下发，手改无效（重启被真值覆盖） |
| /opt/soc-bridge/maintenance.json | 维护窗口（存在即抑制建单） |
| /opt/soc/topology.yaml | 拓扑与存活基线唯一事实源（改后重启 sec-exporter，验 net_probe_config_loaded=1） |
| ops/rules.yaml | 告警规则唯一事实源（检测/干跑/部署/桥路由同源） |
| ops/sources.yaml、ops/log_contract.md、ops/fixtures/ | 源注册表 / 日志契约 / 回归基准 |
| ops/worker/agents/*.md | 三岗位提示词（启动时加载，改后重启 poller 生效） |
| ops/worker/llm.env | GLM 大脑凭据（权限 600，不进代码不进文档） |
| systemd 单元 | soc-bridge / feishu-ws / logwall / sec-exporter（.138 常驻） |

## 附录 C · 术语表

| 术语 | 含义 |
|---|---|
| 闭环 | 从日志产生到处置回执的全链路可追踪循环 |
| 事件定义 | Graylog 中「多条日志聚合成一件事」的查询+阈值规则（rules.yaml 管理） |
| 收敛键 | 事件定义 + 分组值（如同源 IP），用于归并重复事件 |
| turn | 一次派工/发言流水（router/worker/closer/reviewer/human 五种角色） |
| 租约 | Agent 领取 turn 后的 90 秒独占期，防止双领 |
| 富化 | 建单后反查日志补齐攻击上下文（src_ips 分布/样本/关联单） |
| 快车道 | 枚举动作（WAF 封禁类）的执行路径 |
| 慢车道 | runbook 自由步骤的执行路径（sha256 固化 + 三重闸门） |
| 熔断（escalate） | AI 复核 2 轮不收敛自动转人工 |
| 灰度并行 | 新旧两个 poller 实例并行领单、执行环单侧运行的过渡态 |
| 干跑 | 上线前对查询按 24h 算量，防止噪声规则进生产 |

## 附录 D · 配套文档索引

| 文档 | 定位 |
|---|---|
| SOC安全运营闭环-架构说明.md | 分层架构与组件实现权威说明 |
| 全链路阶段详解-从日志到关单.md | 11 个阶段的讲解版拆解 |
| 技术方案演进.md | 方案历史唯一事实源（v1.0→v1.3 五件事格式） |
| 服务器资产台账.md / topology.yaml | 资产与依赖取证 |
| 日志接入矩阵.md / ops/log_contract.md | 采集接入与契约 |
| ops/rules.yaml / ops/sources.yaml / ops/onboard_source.md | 检测规则与接入作业 |
| 故障等级划分.md | 两套等级体系与阈值 |
| 项目职责规划-四岗位讲解版.md | 岗位职责与技术映射 |
| 安全运营闭环-实施清单.md | 建设过程与验收记录 |
| 内部交接文档 | 架构、凭据、踩坑库（不含于本交付文档） |
