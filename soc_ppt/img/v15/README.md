# v1.3-UI 大屏改版 · 生成物清单与项目现状（2026-12-02）

本目录是大屏展示评审/改版批次的全部生成物，存放于当前 profile（hengshu）。

## 截图索引

### 现网最新（2026-12-02 15:38，v1.4–v1.10 更新后，p_ 前缀）
- p_board.png — /board 全景大屏（AI 班组条 + 七阶段，1600x900）
- p_cmdb.png — /cmdb 资产中心（18 资产 / 29 边，含 fw-02/waf-03/web-02/gw-01/attacker-01，1920x1080）
- p_cmdb_phys.png — /cmdb「物理」视图（2026-12-02 新增）：真实物理链路图——互联网段(attacker-01 .100)→山石 fw-02(DNAT 4001 .3:80→.165:80)→奇安信 waf-03(5.x/4.x 串联 GE1/GE2)→物理交换机(.254/.4.2 双归)→内网 6 资产 + 靶机/遗留/gw-01 出口 + Graylog syslog 平面；拓扑面板「逻辑/物理」双 tab，物理段结构化于 topology.yaml `physical:`（15 链路均带台账证据，悬停可见）
- p_tickets.png — /tickets 工单总览（默认在途视图 + 状态堆叠条，1600x900）
- p_agents.png — /agents AI 班组页（三角色战位 + 派工流，1920x1080）
- p_review.png — /review 成效复盘页（118 单口径：闭环 94.4% / MTTA 6.7 分 / MTTR 31.0 分，1920x1080）
- p_attack.png — /attack 攻击态势页（43 张 sec 单真实数据，1920x1080）
- p_detail_chg.png — /t/{id} 详情页（tk-20261202-104049-0b93，v1.7 误报反馈 + v1.10 ±30min 变更块）
- p_portal.png — /portal 统一运营门户（左侧分组导航 + 右侧 iframe 内嵌，同源 8 页保活；Grafana/Graylog XFO deny 走新窗口；健康灯+值守模式+hash 深链）

### 12-01 部署日版本（对照留存）
- detail_v15.png / board_v15.png / cmdb_v15_1600.png / tickets_v15b.png / emb_agents.png / emb_review.png / emb_attack2.png

## 当日结论摘要

- 生产=工作区 md5 `7eff330f…` 一致，soc_bridge.py 9309 行；9 个展示面全部 200 在线
- 数据现状：118 张工单（107 closed / 4 advised / 2 executed / 2 need_approval / 3 rejected）；CMDB 18 资产 29 边；43 张 sec 单
- v1.7/v1.10 对展示层的增强已验证生效：详情页误报反馈元素、±30min 变更关联块、/api/review 的 fb 口径

## 建议实施状态（2026-12-02 晚已全部完成并部署）

1. ✅ **P1（bug 级）attack_data 目标解析**：sec 定义语义映射（WAF 类→waf-03、山石/防火墙类→fw-02）+ runbook target 回查；生产 40 事件归集 waf-03×18 + fw-02×9（原仅 mon-01×3）
2. ✅ **P2 变更流展示位**：v1.10 详情页 ±30min 变更块 + /api/changes（部署钩子自动上报）已在 v1.10 批次落地，/board 实时执行动作流也可见变更事件
3. ✅ **P3 互联网演练链路**：v1.8/v1.9 已建链路；/attack 页攻击源→fw-02/waf-03 路径图修复后即为该叙事的画面承载
4. ✅ **P4 评测基线**：v1.10 已冻结评测集 v1（109 张，基线 93.6%），eval_judge 报告在 soc-workspace；页面级展示卡未做（数据已在演进文档）
5. ✅ **补充完成**：Grafana 指挥中心更新（fw-02 威胁日志速率 / waf-03 攻击拦截速率两块新面板 + OPNsense 三块标注"遗留"，exporter 新增 hillstone_event/waf_attack 计量）；日志墙 .139 源描述改为"已下线·旧 WAF/靶机"；portal 底注改动态计数
6. ⏳ 未做（待批）：Grafana allow_embedding 解锁内嵌；/agents 显示 RAG 命中数（依赖首个真实 [rag] turn）；LibreNMS 纳管清单核实（需登录）

## 12-02 晚变更记录

- soc_bridge.py：attack_data 目标解析三层修复（9879 行，md5 dfd4b896 双端一致）
- sec_exporter.py：+hillstone_event/waf_attack 计量（1h+24h；md5 3d4cc4b5）
- logwall.py：.139 源描述更新（md5 1e7e1dea）
- topology.yaml：web-01(.139)/waf-02(.149) status+layer → retired（md5 6360177f，备份 bak-20261202-pre-retire）
- Grafana sec-ops-center v6：OPNsense×2 标注遗留、+山石/奇安信两块速率面板
- 排练手册实测基准数：更新为 12-02 晚口径（123 单/18 资产/29 边/83%·56%·61%/11 targets/9879 行 dfd4b896）
- 三服务 active，journalctl 零 error，outbox 干净
