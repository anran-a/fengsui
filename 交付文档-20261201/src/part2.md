## 3 资产清单

### 3.1 网络拓扑与出口链路

- 管理网段：192.168.3.0/24，网关 192.168.3.1（物理网关 / 上游 DNS / DHCP，不归本项目运维）。
- 时钟底座：.3（PVE 宿主机）chrony stratum 2 对内网授时（allow 192.168.3.0/24），全网时区统一 Asia/Shanghai。
- 历史出口链路（2026-11-27 拓扑改造后、2026-11-30 边界设备退役前）：互联网 → 山石边界防火墙 WAN 172.16.0.2 / LAN 192.168.5.1 → 奇安信 WAF（192.168.5.2）→ 交换机（192.168.4.2 / 192.168.3.254）→ 内网 192.168.3.0/24。
- **2026-11-30 边界调整**：山石边界防火墙 SG-6000-A2700（管理地址 192.168.5.1，旧地址 .147）经用户确认停用退役（status=retired），已移出探活与告警，`fw_session_lookup` 研判工具同步下线（schema 摘除、handler 保留）；台账、别名与历史日志映射保留供检索。恢复监控 = topology 改回 active + 重启 sec-exporter + 恢复工具 schema + 重启 poller。
- 边界链路上的奇安信 WAF（192.168.5.2）日志尚未接入 Graylog，属已知覆盖缺口（见 7.4 节）。

### 3.2 资产台账（CMDB 实测 14 项）

数据源：生产 CMDB 接口 `/api/cmdb`（实测 2026-12-01 14:50）与拓扑唯一事实源 `.138:/opt/soc/topology.yaml`（updated_at 2026-11-30）。覆盖度 KPI：**总计 14 项 / 指标覆盖 11 / 日志接入 9 / 台账在管 9**；分层：平台层 4、服务层 3、边界层 4（含外部网关）、未确认 2、已退役 1。

| ID | IP | 名称 | 层 | 状态 | 重要度 | 存活判定 | 探活端口 | 日志类型 |
|---|---|---|---|---|---|---|---|---|
| pve-01 | 192.168.3.3 | PVE 虚拟化宿主机 | platform | active | 1 | node_exporter | — | system |
| log-01 | 192.168.3.137 | Graylog 日志中心 | platform | active | 1 | node_exporter | — | system |
| mon-01 | 192.168.3.138 | AIOps 监控平台（soc-bridge 等） | platform | active | 1 | node_exporter | — | system |
| agent-01 | 192.168.3.152 | AI 研判执行主机（poller） | platform | active | 2 | TCP 探活 | 22 | — |
| dns-01 | 192.168.3.134 | 内网 DNS（BIND9） | service | active | 1 | node_exporter | — | system |
| mail-01 | 192.168.3.135 | 邮件服务器（postfix+dovecot） | service | standby | 3 | node_exporter | — | system |
| web-01 | 192.168.3.139 | WAF（nginx+ModSecurity+CRS） | service | active | 2 | node_exporter | — | waf_access / waf_error / waf_audit |
| fw-01 | 192.168.3.142 | OPNsense 防火墙 | edge | active | 2 | TCP 探活 | 22, 80 | filterlog / system |
| fw-02 | 192.168.5.1 | 山石边界防火墙 SG-6000-A2700 | edge | **retired** | 2 | 无（退役） | 22, 443 | hillstone_event / hillstone_threat |
| waf-02 | 192.168.3.149 | 山石虚拟 WAF SG-6000-WV02 | edge | active | 3 | TCP 探活 | 22, 443 | hillstone_event |
| gw-01 | 192.168.3.1 | 物理网关 / 上游 DNS / DHCP | edge | external | 1 | 无（外部） | — | — |
| unknown-110 | 192.168.3.110 | CentOS 7（用途未确认） | unknown | standby | 3 | TCP 探活 | 22 | — |
| unknown-114 | 192.168.3.114 | CentOS 7（用途未确认） | unknown | standby | 3 | TCP 探活 | 22, 80 | — |
| retired-140 | 192.168.3.140 | OPNsense 尝试机（已放弃） | retired | retired | 3 | 无 | — | — |

资产状态语义：active 在线提供服务（纳入存活告警）；standby 在线无业务（只做可达性检查）；planned 已就位未启用；retired 已下线（仅历史对照）；external 不归我方运维。source_aliases 别名机制解决「OPNsense.internal 非 IP、山石报文头是序列号」等检索映射问题；未登记 IP 一律降级为「未登记」，不推断角色。

### 3.3 PVE 虚拟机清单（宿主机 .3）

| VMID | 名称 | 内存 | 磁盘 | 对应 IP | 角色 |
|---|---|---|---|---|---|
| 104 | dns | 4G | 32G | .134 | 内网 DNS |
| 105 | mail | 2G | 32G | .135 | 邮件服务 |
| 106 | graylog | 8G | 200G | .137 | 日志平台（盘 200G、文件系统仅 82G，扩容遗留） |
| 107 | AIOps | 8G | 100G | .138 | 监控与工单中枢 |
| 108 | WAF | 8G | 100G | .139 | WAF |
| 109 | OPNsense | 4G | 32G | .142 | 防火墙（ZFS 整盘安装） |
| 100/101/102/103 | nginx-controller / win11 / http01 / win11-yxh | 8-16G | 32-500G | 待确认 | 预留/桌面机（与 .110/.114 的对应关系待确认） |

全部 VM 网卡 virtio、桥接 vmbr1；存储 local-lvm（thin，5.4T）。虚拟化层曾解决的硬问题：Graylog 起不来根因是 kvm64 CPU 无 AVX 指令致 MongoDB SIGILL，改处理器类型为 host 后恢复。

### 3.4 资产依赖关系（26 条边，全部带取证依据）

topology.yaml 依赖边分四类，每条必须带 evidence（可复现依据）与 verified_at，超 90 天未确认的边降级为「推测」，禁止用于告警抑制或自动处置：

| 类别 | 条数 | 明细 |
|---|---|---|
| hosted_on（虚拟化承载） | 6 | pve-01 → dns/mail/log/mon/web/fw-01（VMID 104-109） |
| logs_to（日志外发） | 8 | 六台 system 主机与 fw-01 走 .137:1514/UDP；web-01 的 modsec_audit 走 1517/TCP；fw-02、waf-02 走 1514/UDP（24h 实测量见 topology.yaml evidence） |
| depends_on（运行依赖） | 9 | 各主机 DNS → .134；.134 → .1（转发）；mon-01 → log-01（Graylog REST 富化）；agent-01 → mon-01 / log-01（领单与样本反查） |
| upstream（网络出口） | 3 | fw-01 / fw-02 / waf-02 → gw-01 |

### 3.5 日志源接入矩阵（7 类源）

| log_type | 来源设备 | 采集通道 | 解析规则 | kind（路由域） | 契约要点 |
|---|---|---|---|---|---|
| waf_access | .139 nginx | UDP 1514（nginx 原生 syslog 仅 UDP，tag=waf_access） | 规则 02/02b/05 | sec | src_ip/http_status/action 必填；4xx/5xx → block |
| waf_error | .139 nginx error | UDP 1514 | 规则 03 | sec | rule_id（如 949110）；severity 取 [severity "N"] |
| modsec_audit | .139 ModSecurity 审计 | RawTCP 1517（rsyslog imfile 读单行 JSON） | 规则 04 | sec | src_ip（client_ip）；审计 JSON 单行化 |
| filterlog | .142 OPNsense | UDP 1514（syslog-ng 远程日志） | 规则 01/01b | sec | 23 列 CSV 按协议文本位置解析；block/reject → severity=5 |
| hillstone_event | .147/.149 山石 | UDP 1514 | 规则 10/10b | ops | 报文头第二字段是「序列号(vsys)」→ hs-devices 查表还原设备名；设备 IP 记 device_ip 不写 src_ip |
| hillstone_threat | .147/.149 山石 | UDP 1514 | 规则 11/11b/11c | sec | threat_name/severity/attacker/victim |
| system | .3/.134/.135/.137 不转/.138/.139 五台 Linux | UDP 1514（rsyslog：auth/authpriv、daemon、cron、kern.warning+、local0/1） | 规则 08 | ops | device=source；PRI 级别由 Syslog input 解码为 level |

新增源接入必须先入册 `ops/sources.yaml`（源注册表：采集路径/解析规则/契约字段/fixtures 路径），再照 `ops/onboard_source.md` 八步作业单执行；解析实现可按源插拔（pipeline / Vector / 设备直出）。fixtures 回归基准：4 源有真实样例、3 稀疏源如实落空标注「待造数据」，现行解析 10/10 PASS。

### 3.6 观测面与服务端口清单（9 处展示面，实测全在线）

| 展示面 | 地址 | 数据源 | 说明 |
|---|---|---|---|
| 工单中心（默认首页） | .138:8090/ 与 /tickets | soc-bridge | 在途视图、状态堆叠条、一键切全部/单状态 |
| 工单详情页 | .138:8090/t/{id} | soc-bridge | 研判卡（verdict/severity 中文归一/置信度条）、七阶段 trace 横条、执行轮次卡、样本日志关键词高亮 |
| AI 全景处置大屏 | .138:8090/board | soc-bridge + trace | AI 班组条 + 七阶段流水线 + 焦点工单步进，2s 轮询 |
| CMDB 一屏化 | .138:8090/cmdb | topology.yaml + Prometheus | 100vh 一屏、SVG 依赖拓扑、失联描红 |
| AI 班组页 | .138:8090/agents | agents 表 | 三角色战位卡 + 派工流 ticker（5s） |
| 成效复盘页 | .138:8090/review | /api/review | 自动闭环率/MTTA/MTTR/执行成功率/误报识别率 + 14 天趋势（60s） |
| 攻击态势页 | .138:8090/attack | /api/attack | 攻击源→目标 SVG 流动连线 + 处置徽章（10s）；演练流量常驻标注 |
| 轮播壳 | .138:8090/cycle | iframe | ?pages=board,cmdb,logwall,agents&sec=30 大屏轮播 |
| 日志墙 | .138:8088 | Graylog REST | 逐条日志实时流、15s 统计缓存 |
| Grafana 双看板 | .138:3000 | Prometheus | 「安全运营指挥中心」（21 面板）+ 主机监控 |
| Graylog 控制台 | .137:9000 | — | 检索/管道/事件定义管理 |
| LibreNMS | .138:80 | SNMP | 设备纳管 |
| Prometheus | .138:9090 | — | 指标查询（仅查询界面，不计展示面） |

关键服务端口：soc-bridge 8090/TCP、日志墙 8088/TCP、sec-exporter 9201/TCP、Graylog 9000/TCP、采集 Input 1514/UDP 与 1517/TCP、node_exporter 9100/TCP、SNMP 161/UDP、Grafana 3000、LibreNMS 80、Prometheus 9090。

### 3.7 存活判定与静默检测策略

「设备彻底不可达」是日志驱动架构的结构性盲区（没日志 ≠ 设备挂了），因此按资产类型分三路判定，全部由 sec-exporter 输出 net_probe_* 指标、Prometheus 收录：

| 判定路 | 规则 | 覆盖 |
|---|---|---|
| prometheus | up{job=node} == 0 持续 5 分钟 | 六台有 node_exporter 的主机 |
| logflow | now − last_log_at > max_gap_sec | 仅 7×24 必产 system 日志的 5 台主机；web/fw 类资产显式排除（有流量才产日志，静默是常态） |
| tcp_probe | net_probe_up_any == 0 持续 5 分钟（任一端口通即在线，单端口关闭不算故障） | fw-01、waf-02、.110、.114、agent-01（fw-02 退役后移出） |

探活虚拟单由 soc-bridge 桥内直接生成（不经 Graylog）：server-08 设备失联（持续 3 分钟不可达才建单，不受维护窗口抑制）、server-09 探活采集异常（监控瞎了比设备宕机更该报）。已知缺口：net_probe 指标已有数据，Prometheus 侧告警通知通道尚未建立（无 rule_files / alertmanager）。

## 4 业务逻辑明细

### 4.1 工单生命周期（9 态状态机）

工单状态唯一真相在 `tickets.status`，只允许经 `submit_result()` / `submit_execute()` / `decide` 等收口函数推进：

| 状态 | 含义 | 推进者 |
|---|---|---|
| new | 新单等 AI | create_ticket |
| analyzing | 已被 AI 领取研判中 | claim_turn |
| need_approval | 有结构化动作，等人工批准 | submit_result |
| advised | 已研判等人工动手（主机侧/熔断转人工） | submit_result |
| approved | 已批准，approved_action 已快照 | decide approve |
| executing | 正在执行 | soc_agent act |
| executed / exec_failed | 执行成功 / 失败 | submit_execute |
| rejected | 驳回（含「批准后未执行」的撤回） | decide reject |
| closed | 误报归档 / 人工关单 | submit_result / decide close |

submit_result 落点判定顺序：escalate → advised；needs_approval → need_approval；server-*/service-* → verify_server_ticket() 实时复核 Prometheus 三态后决定 advised 或 closed（服务故障没有可批准动作 ≠ 已解决，防自愈单积压）；其余 → closed。

### 4.2 七阶段轨迹（trace）

每张工单从生到死钉七颗轨迹钉：`ingest（接入）→ enrich（上下文富化）→ notify（通知）→ analyze（AI 研判）→ approve（人工审批）→ execute（动作执行）→ reply（结果回执）`，每颗记录 stage / actor / status / dur_ms。trace 单独建表的原因：journal 日志格式不稳、无法按工单聚合、前端消费不了——只靠 status 字段画不出「谁在哪一步做了什么、花了多久、为什么失败」。大屏四个刻意取舍：流水线按工单去重（否则出现「通知 16 > 接入 14」的反漏斗）；notify 取首次时间（取最后会让时间轴倒流）；exec_failed 不算终态；维护窗口抑制的 ingest 不进主流，只在标题显示「· 抑制 N」。

### 4.3 三岗位派工与 turn 推进

**路由规则（规则层先行，LLM 兜底）**：

| 工单标题前缀 | 承办岗 | 研判指令 |
|---|---|---|
| sec-* | sec-eng（开物） | 安全事件：定性（是否误报/多严重）并给出白名单内的处置动作 |
| server-* / service-* | ops-eng（格物） | 主机侧故障：只读诊断为主，必要时提 runbook 处置计划 |
| 已知误报模式（fp_patterns） | pm（天工） | 亲自验证后关单 |
| 前缀打不出去 | pm 兜底 | LLM Router 归类转派（实测：无前缀测试单被 pm 领取后转派 sec-eng，`advanced={"next":"sec-eng"}`） |

**领取互斥（无中心调度器）**：claim_turn 四原子条件——assignee 是自己 + 是该单本轮最小未完成 seq + 该单无活跃租约 + 全局并行未超 max_parallel=3；用 SQLite `BEGIN IMMEDIATE` 包住 SELECT+UPDATE。三个数字共同保证互斥：长轮询挂起最长 25 秒 + 租约 90 秒 + 心跳 15 秒；租约看门狗 15 秒扫一次，连续 3 次未完成置 failed 收回重派。

**turn 推进矩阵（_advance_turn）**：

| 当前角色 | 条件 | 下一动作 |
|---|---|---|
| router | 指派人合法 | 建 seq=2 worker（skip_handles 允许 PM 跨域裁量） |
| router | 指派人非法 | 回退规则层 assignee；仍不行则挂起并写 trace(warn) |
| worker | 提 handoff | 建 seq=3 closer（pm 关单裁决） |
| worker | needs_review=true | 建 seq=3 reviewer（pm 复核） |
| worker | 其他 | submit → submit_result 收口 |
| closer/reviewer | 有异议且 round<2 | worker-retry（round+1） |
| closer/reviewer | 有异议且 round≥2 | escalate 熔断转人工 |
| closer | 判 false_positive | 关单 |
| closer | 既未判误报也未同意 | escalate 兜底 |

### 4.4 收敛与升级（归并 / 拆单提级）

收敛键 `corr_key = 事件定义 + 分组值`（如同源 IP）。建单时：命中 24h 内未结单 → 归并（recur_count+1、last_at 更新，返回原单号，不刷屏）；命中但已处置 / 已卡住 6h → **拆新单并提级**（防止收敛变成瞒报）。这对取舍的目标是「既避免同一攻击源刷屏，又不能让重复攻击被静默吞掉」。

### 4.5 故障与事件分级（两套等级，初判 → 复核）

| 维度 | 事件级 priority | 研判级 severity |
|---|---|---|
| 谁决定 | 事件定义预先写死（rules.yaml） | AI 研判时依据日志证据给出 |
| 何时产生 | 建单那一刻 | 研判回写时 |
| 存在哪 | tickets.priority（整数 1~5，数字越小越急） | tickets.result JSON 的 severity 字段（low/medium/high） |
| 用途 | 卡片配色、默认排序（无权限含义） | **有约束力**：执行闸门（详见 4.7） |

四级定义（S1 紧急 / S2 严重 / S3 一般 / S4 提示）与阈值取自 ops/prom_snapshot.py 现有实现（根分区 80%/90%、内存可用 15%/5%、load/核 1.5/3.0、CPU 85%/95% 等，crit → 至少 S2，叠加「已造成业务影响」才升 S1）。权限矩阵落地两处：verdict 误报 → 复核自动关单（S4 语义）；severity 非 low/medium → 必须人工二次确认才能执行。研判卡对 severity 做中文归一展示；事件级 priority 的 7 条复核建议（如 server-02 OOM 建议由 4 调至 2）与卡片配色单调化属待批事项（见 7.4 节）。

### 4.6 人工审批闸门

**入口与形态**：内网无法被飞书回调，feishu_ws.py 主动外连 open.feishu.cn 订阅 card.action.trigger，把按钮事件转成对 127.0.0.1:8090 的本地调用（HTTP 回调模式保留备份）。卡片五态：need_approval（批准/驳回/详情）、advised+escalate（输入框+「提交并让 AI 重判」）、approved/executing/executed/exec_failed（灰「已批准」）、rejected（灰）、closed（详情）。2026-11-30 修复后，高危单在飞书卡片与网页详情页双入口都有「确认执行（高危）」按钮，批准通知文案按 severity 分流。

**判定安全原则**：按钮判定只看库里的 decision，不读卡片 value（客户端字段可改，不能作为判断依据）；灰按钮走 action=noop 仅回 toast。

**decide 幂等与撤回规则**：同向重复点击直接成功且不刷决策人/时间；reject 只能反转「仍停在 approved、从未执行、从未二次确认」的单且必须写备注；close 只允许从 advised/need_approval/new/analyzing 进入；**approved 单不可直接关闭**（400 拒绝），撤回走 reject。

**高危二次确认**：action=confirm 只补 confirmed_at 时间戳，不改「已批准」事实；执行环只放行带 confirmed_at 的高危单。

**熔断后人工拉回**：卡片表单 → /rejudge → 人工输入落成 role='human' 的 turn，新建 worker turn、状态回 analyzing；不占 AI 的 2 轮熔断额度，每单上限 5 次。审批/回写/通知四个写接口（decide/rejudge/followup/notify）要求 X-Approval-Token，无令牌一律 401（2026-11-30 加固）。

**分级催办**：advised/need_approval 等待超 30min / 2h / 8h 时 escalate_loop 原地更新卡片并 @ 值班人，每轮最多 2 张、间隔 1.5s 防飞书频控。

### 4.7 执行闸门与动作约束

**快车道（枚举动作）**：只认 ACTION_REGISTRY——waf_block_ip / waf_block_subnet / waf_unblock_ip / waf_observe（waf_rate_limit 注册未启用）。AI 的自由文本在服务端被 normalize_action 强校验（动作枚举、TTL、IP 格式），不合法直接拒绝。

**慢车道（runbook）**：normalize_plan 要求 target_host 为纯 IP 且在 RUNBOOK_HOSTS 白名单（.139/.135/.138/.147/.134，写死在代码里）、steps 为 {cmd, expect}、禁 &&；含写操作必须有 verify。审批时对计划做规范化 JSON 的 sha256 固化，执行前复核——批准后改一个字即拒。

**执行闸门（execLoop）**：仅 severity=low/medium 自动执行；high 或未标注必须 confirmed_at 有值——缺一跳过并记日志，是设计不是故障。当前灰度期执行环由 .152 侧 SOC_EXEC=0 关闭（见 5.5 节）。

**失败语义**：执行不重试——失败由执行器回写 exec_failed 并带日志交人判断；「AI 不能自报成功」：执行结果只能由执行器带 X-Agent-Token 写入。

### 4.8 兜底与自愈机制

| 机制 | 触发 | 行为 |
|---|---|---|
| _submit_or_fallback | AI 回写被 normalize 拒绝 | 转 advised + escalate 标记 + 保留原提案，卡片出现输入框，绝不无声卡死 |
| escalate_loop | advised/need_approval 超 30min/2h/8h | 原地更新卡片并 @ 值班人 |
| watchdog_turns_loop | 租约过期 | 收回 turn 重派，3 次置 failed |
| outbox_loop | 飞书推送失败 | 落 feishu_outbox 表，next_at 退避重试，6 次后 gave_up（落表重启可续） |
| reconcile_advised | 人工/定时 | 重新探活 advised 单，已恢复的自动关单 |
| 维护窗口 | maintenance.json 存在（TTL 内） | 抑制建单只写 trace(warn)——防部署重启被误报；已知短板：抑制的事件不补投 |
| analyze_stale_sweep | analyzing 且无 pending/granted 轮次超 30 分钟（60s 一轮） | 自动落 advised 收口（上线首日即清 7 张卡单） |

### 4.9 通知与回执分层

三层通知设计：卡片原地更新（状态一变就换按钮，避免重复点）→ 群内引用回复（以发言者身份追加，turn_speak 会 @ 下一棒机器人）→ **权威出口由系统亲自说**（熔断转人工时，即使 LLM 发言写「退回重判」，系统也补一条「已自动转人工」，避免文案与真实行为打架）。推送失败全部落 outbox 退避重试，重启可续。
