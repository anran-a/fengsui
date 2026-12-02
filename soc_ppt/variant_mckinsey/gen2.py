# -*- coding: utf-8 -*-
"""gen2.py：组装搭建实录版（新亮色模板 + 动画）并保存"""
import sys
sys.path.insert(0, '/home/hermes/fengsui/soc_ppt')
from ppt_lib2 import render_slide
from pptx import Presentation
from pptx.util import Inches
from build_content_a import content_a
from build_steps1 import steps1
from build_steps2 import steps2
from build_content_c import content_c

slides = content_a() + steps1() + steps2() + content_c()
OUT = '/home/hermes/fengsui/参赛汇报-搭建实录版-MCKINsey.pptx'

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
total = len(slides)
for i, sd in enumerate(slides, 1):
    render_slide(prs, sd, i, total)
prs.save(OUT)
print(f"slides={total} saved={OUT}")

for i, s in enumerate(slides, 1):
    title = ""
    for el in s.get('els', []):
        if el['k'] == 't' and el.get('ls') and el['ls'][0][1] >= 20:
            title = el['ls'][0][0]; break
    print(f"{i:02d} {title[:40]}")
