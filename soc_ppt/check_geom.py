# -*- coding: utf-8 -*-
"""几何自检：文本溢出估算 + 元素越界检查"""
import sys, math
sys.path.insert(0, '/home/hermes/fengsui/soc_ppt')
from slides_part1 import part1
from slides_part2 import part2, part2_open
from slides_part3 import part3
from ppt_lib import PW, PH

open_slides = part2_open(); p1 = part1()
slides = p1[:5] + open_slides + p1[5:] + part2() + part3()

def text_w(s, size):
    w = 0
    for ch in s:
        w += size if ord(ch) > 0x2E7F else size*0.62   # CJK 全宽, 拉丁 0.62
    return w/72.0

issues = []
for idx, sd in enumerate(slides, 1):
    for el in sd.get('els', []):
        k = el['k']
        if k == 't':
            x, y, w, h = el['x'], el['y'], el['w'], el.get('h', 0.5)
            need = 0
            for (t, size, c, b) in el['ls']:
                lines = max(1, math.ceil(text_w(t, size)/max(w, 0.1)))
                need += lines*size*1.32/72
            need += 0.06*len(el['ls'])
            if need > h + 0.35:
                issues.append(f"S{idx} 文本可能溢出: need={need:.2f} h={h} @({x},{y},{w}) {el['ls'][0][0][:22]}")
            if x < 0.3 or x+w > PW-0.25 or y < 0.2 or y+h > PH-0.12:
                issues.append(f"S{idx} 文本越界: @({x},{y},{w},{h})")
        elif k in ('p', 'chip', 'chev', 'ar'):
            x, y, w, h = el['x'], el['y'], el['w'], el['h']
            if x < 0.3 or x+w > PW-0.25 or y < 0.2 or y+h > PH-0.12:
                issues.append(f"S{idx} 形状越界: @({x},{y},{w},{h}) {k}")
        elif k == 'tbl':
            x, y = el['x'], el['y']
            hh = el.get('rh', 0.42)*len(el['rows'])
            if x + sum(el['cw']) > PW-0.25:
                issues.append(f"S{idx} 表格超宽: {sum(el['cw']):.2f}")
            if y + hh > PH-0.4:
                issues.append(f"S{idx} 表格过高: 底={y+hh:.2f}")

print(f"共 {len(slides)} 页, 发现 {len(issues)} 个疑似问题:")
for i in issues: print(" -", i)
