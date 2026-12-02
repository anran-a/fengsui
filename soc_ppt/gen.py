# -*- coding: utf-8 -*-
"""组装并生成 PPTX"""
import sys
sys.path.insert(0, '/home/hermes/fengsui/soc_ppt')
from ppt_lib import build
from slides_part1 import part1
from slides_part2 import part2, part2_open
from slides_part3 import part3

open_slides = part2_open()
p1 = part1()
slides = p1[:5] + open_slides + p1[5:] + part2() + part3()
n = build(slides, '/home/hermes/fengsui/SOC安全运营闭环-参赛汇报.pptx')
print(f"slides={n}")
for i, s in enumerate(slides, 1):
    print(f"{i:02d} {s.get('title') or '(无标题页)'}")
