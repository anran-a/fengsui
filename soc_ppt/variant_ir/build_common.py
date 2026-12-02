# -*- coding: utf-8 -*-
"""Step 页与通用页构造器（新亮色模板）"""
from ppt_lib2 import *

IMGDIR = "/home/hermes/fengsui/soc_ppt/img/"
IMGDIM = {  # 已知像素尺寸（宽,高）
  "board": (1600, 900), "tickets": (1600, 900), "cmdb": (1600, 900),
  "logwall": (1600, 900), "ticket_detail": (1600, 620), "prom_targets": (1600, 900),
  "term_pve": (1280, 484), "term_scan": (1280, 316), "term_health": (1280, 268),
  "term_md5": (1280, 240), "term_metrics": (1280, 268), "term_outbox": (1280, 244),
}

def step_slide(no, phase, title, sub, choice, why, img, cap, ev_note, demo, notes,
               extra_els=None, choice2=None):
    """标准搭建步骤页：选择→为什么→图片证据→实操联动"""
    els = [
      dict(k='chip', x=MX, y=0.42, w=1.35, h=0.42, t=f"STEP {no:02d}", f=ACC,
           tc="FFFFFF", s=13, b=True),
      dict(k='t', x=MX+1.55, y=0.36, w=CW-1.55, h=0.6, ls=[(title, 24, INK, True)]),
      dict(k='t', x=MX+1.55, y=0.96, w=CW-1.55, h=0.35, ls=[(sub, 12, SUB, False)]),
      dict(k='p', x=MX, y=1.32, w=CW, h=0.02, f=LINE),
      # ---- 选择 strip（动画组1）----
      dict(k='chip', x=MX, y=1.5, w=1.1, h=0.44, t="选择", f=ACC, tc="FFFFFF",
           s=12, b=True, anim_group=1),
      dict(k='t', x=1.85, y=1.48, w=CW-1.25, h=0.5,
           ls=[(choice, 13.5, INK, True)], anim_group=1),
    ]
    if choice2:
        els.append(dict(k='t', x=1.85, y=1.86, w=CW-1.25, h=0.35,
                   ls=[(choice2, 12, SUB, False)], anim_group=1))
    # ---- 为什么（动画组2，左栏）----
    wy = (2.32 if choice2 else 2.14)
    els.append(dict(k='chip', x=MX, y=wy, w=1.1, h=0.42, t="为什么", f=ACC2,
               tc="FFFFFF", s=12, b=True, anim_group=2))
    yb = wy + 0.56
    for b in why:
        els.append(dict(k='t', x=MX, y=yb, w=6.15, h=0.5,
                   ls=[(b, 12, SUB, False)], anim_group=2))
        yb += 0.62
    # ---- 右侧图片证据（动画组3）----
    iw = 5.73
    pw, ph = IMGDIM[img]
    ih = iw * ph / pw
    els.append(dict(k='img', path=IMGDIR + img + ".png", x=7.0, y=1.5, w=iw,
               anim_group=3))
    els.append(dict(k='t', x=7.0, y=1.5+ih+0.08, w=iw, h=0.4,
               ls=[("▲ " + cap, 10.5, FAINT, False)], anim_group=3))
    # ---- 证据要点（动画组4，图片下方）----
    ey = 1.5+ih+0.5
    els.append(dict(k='p', x=7.0, y=ey, w=iw, h=1.1, f=PANEL, ln=LINE, anim_group=4))
    els.append(dict(k='t', x=7.2, y=ey+0.14, w=iw-0.4, h=0.9,
               ls=[("证据要点", 12.5, ACC, True), (ev_note, 11.5, SUB, False)],
               anim_group=4))
    # ---- 实操联动（动画组5，底部）----
    els.append(dict(k='chip', x=MX, y=6.42, w=CW, h=0.5, t=demo, f=PANEL2,
               tc=ACC, s=12, anim_group=5))
    sd = dict(kicker=None, title=None, els=els, notes=notes, footer=
              f"天工开物 · SOC 智能安全运营闭环平台  ·  {phase}  ·  主讲：{speaker}" if False else
              f"天工开物 · SOC 智能安全运营闭环平台")
    if extra_els:
        sd['els'] = extra_els + sd['els']
    return sd

def divider(no, phase, title, sub, steps, speaker, notes):
    els = [
      dict(k='t', x=MX, y=1.9, w=CW, h=0.5, ls=[(f"PHASE {no}", 16, ACC, True)]),
      dict(k='t', x=MX, y=2.4, w=CW, h=1.2, ls=[(title, 34, INK, True)]),
      dict(k='t', x=MX, y=3.5, w=CW, h=0.4, ls=[(sub, 14, SUB, False)]),
      dict(k='p', x=MX, y=4.05, w=CW, h=0.02, f=LINE),
      dict(k='t', x=MX, y=4.3, w=CW, h=0.5,
           ls=[("本章 Steps：", 13, ACC, True), (steps, 13, INK, False)]),
      dict(k='t', x=MX, y=4.9, w=CW, h=0.4, ls=[("主讲：" + speaker, 13, SUB, False)]),
      dict(k='p', x=PW-MX-2.6, y=1.9, w=2.6, h=2.4, f=PANEL, ln=LINE),
      dict(k='t', x=PW-MX-2.5, y=2.4, w=2.4, h=1.6,
           ls=[(f"{no:02d}", 52, ACC, True)], a='c'),
    ]
    return dict(kicker=None, title=None, els=els, notes=notes,
                footer="天工开物 · SOC 智能安全运营闭环平台")
