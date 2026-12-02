# -*- coding: utf-8 -*-
"""PPT 渲染引擎：深色科技风 16:9，供 gen.py 使用"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
import copy

# ---- 调色板 ----
BG    = "0B1626"   # 深海军蓝底
PANEL = "152740"   # 面板
PANEL2= "1D3352"   # 亮面板
CYAN  = "29D3E8"
BLUE  = "4C8DFF"
ORANGE= "F5A623"
GREEN = "3DDC97"
RED   = "FF6B6B"
TXT   = "F2F6FA"
SUB   = "9FB3C8"
FAINT = "64748B"
FONT  = "微软雅黑"

PW, PH = 13.333, 7.5
MX = 0.6                      # 页边距
CW = PW - 2*MX                # 内容宽

def _rgb(c): return RGBColor.from_string(c)

def _set_font(run, size, color, bold, font=FONT):
    f = run.font
    f.size = Pt(size); f.bold = bold; f.name = font
    f.color.rgb = _rgb(color)
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = rPr.makeelement(qn('a:ea'), {}); rPr.append(ea)
    ea.set('typeface', font)

def add_text(slide, x, y, w, h, lines, align='l', anchor='t', sp=4):
    """lines: str 或 [(text,size,color,bold), ...] 段落列表"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(0); tf.margin_top = tf.margin_bottom = Emu(0)
    tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'c': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(lines, tuple): lines = [lines]
    if isinstance(lines, str): lines = [(lines, 14, TXT, False)]
    for i, (txt, size, color, bold) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]
        p.space_after = Pt(sp)
        r = p.add_run(); r.text = txt
        _set_font(r, size, color, bold)
    return tb

def add_shape(slide, st, x, y, w, h, fill=None, line=None, text=None,
              size=12, tc=TXT, bold=False, adj=None):
    sp = slide.shapes.add_shape(
        {'r': MSO_SHAPE.ROUNDED_RECTANGLE, 's': MSO_SHAPE.RECTANGLE,
         'o': MSO_SHAPE.OVAL, 'ch': MSO_SHAPE.CHEVRON,
         'ar': MSO_SHAPE.RIGHT_ARROW, 'di': MSO_SHAPE.DIAMOND}[st],
        Inches(x), Inches(y), Inches(w), Inches(h))
    if fill: sp.fill.solid(); sp.fill.fore_color.rgb = _rgb(fill)
    else: sp.fill.background()
    if line:
        sp.line.color.rgb = _rgb(line); sp.line.width = Pt(1)
    else:
        sp.line.fill.background()
    sp.shadow.inherit = False
    if adj is not None:
        try: sp.adjustments[0] = adj
        except Exception: pass
    if text:
        tf = sp.text_frame; tf.word_wrap = True
        tf.margin_left = tf.margin_right = Inches(0.06)
        tf.margin_top = tf.margin_bottom = Inches(0.02)
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        for i, ln in enumerate(text.split("\n")):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = PP_ALIGN.CENTER
            p.space_after = Pt(2)
            r = p.add_run(); r.text = ln
            _set_font(r, size, tc, bold)
    return sp

def header(slide, kicker, title):
    add_shape(slide, 's', MX, 0.42, 0.14, 0.62, fill=CYAN)
    add_text(slide, MX+0.28, 0.36, CW-0.3, 0.3, [(kicker, 11, CYAN, True)])
    add_text(slide, MX+0.28, 0.62, CW-0.3, 0.55, [(title, 26, TXT, True)])

def footer(slide, idx):
    add_text(slide, MX, 7.08, 6, 0.3, [("天工开物 · SOC 智能安全运营闭环平台", 9, FAINT, False)])
    add_text(slide, PW-MX-1.2, 7.08, 1.2, 0.3, [(f"{idx:02d}", 10, FAINT, False)], align='r')

def kpi_card(slide, x, y, w, h, num, label, color=CYAN):
    add_shape(slide, 'r', x, y, w, h, fill=PANEL, line="24405F")
    add_text(slide, x, y+0.18, w, 0.6, [(num, 26, color, True)], align='c')
    add_text(slide, x, y+0.82, w, 0.5, [(label, 12, SUB, False)], align='c')

def table(slide, x, y, cw, rows, fs=12, hfs=12, hc=PANEL2, rh=0.42):
    """cw: 各列宽(英寸); rows[0] 为表头"""
    ncol = len(rows[0])
    tbl = slide.shapes.add_table(len(rows), ncol, Inches(x), Inches(y),
        Inches(sum(cw)), Inches(rh*len(rows))).table
    for j, w in enumerate(cw): tbl.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(rh)
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = _rgb(hc if i == 0 else (PANEL if i % 2 else "11213A"))
            tf = cell.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
            r = p.add_run(); r.text = str(val)
            _set_font(r, hfs if i == 0 else fs, TXT if i == 0 else SUB, i == 0)

def chev_flow(slide, x, y, w, h, items, fill=PANEL2, tc=TXT, fs=11.5, gap=0.06):
    n = len(items); each = (w - gap*(n-1)) / n
    for i, t in enumerate(items):
        cx = x + i*(each+gap)
        add_shape(slide, 'ch', cx, y, each, h, fill=fill,
                  text=t, size=fs, tc=tc, bold=True, adj=0.15)

def render_slide(prs, sd, idx):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = _rgb(sd.get('bg', BG))
    if sd.get('kicker') is not None:
        header(slide, sd['kicker'], sd['title'])
    for el in sd.get('els', []):
        k = el['k']
        if k == 't':
            add_text(slide, el['x'], el['y'], el['w'], el.get('h', 0.5),
                     el['ls'], align=el.get('a', 'l'), anchor=el.get('an', 't'),
                     sp=el.get('sp', 4))
        elif k == 'p':
            add_shape(slide, 'r', el['x'], el['y'], el['w'], el['h'],
                      fill=el.get('f', PANEL), line=el.get('ln'))
        elif k == 'chip':
            add_shape(slide, 'r', el['x'], el['y'], el['w'], el['h'],
                      fill=el['f'], text=el['t'], size=el.get('s', 12),
                      tc=el.get('tc', TXT), bold=el.get('b', True))
        elif k == 'chev':
            chev_flow(slide, el['x'], el['y'], el['w'], el['h'],
                      el['items'], fill=el.get('f', PANEL2), tc=el.get('tc', TXT),
                      fs=el.get('s', 11.5))
        elif k == 'ar':
            add_shape(slide, 'ar', el['x'], el['y'], el['w'], el['h'],
                      fill=el.get('f', "24405F"))
        elif k == 'img':
            pic = slide.shapes.add_picture(el['path'], Inches(el['x']),
                 Inches(el['y']),
                 width=Inches(el.get('w')), height=Inches(el['h']) if el.get('h') else None)
            pic.line.color.rgb = _rgb(el.get('ln', "24405F")); pic.line.width = Pt(1.2)
        elif k == 'kpi':
            kpi_card(slide, el['x'], el['y'], el['w'], el['h'],
                     el['num'], el['lab'], color=el.get('c', CYAN))
        elif k == 'tbl':
            table(slide, el['x'], el['y'], el['cw'], el['rows'],
                  fs=el.get('fs', 12), hfs=el.get('hfs', 12), rh=el.get('rh', 0.42))
    if idx > 1: footer(slide, idx)
    if sd.get('notes'):
        slide.notes_slide.notes_text_frame.text = sd['notes']

def build(slides, out):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(PW), Inches(PH)
    for i, sd in enumerate(slides, 1):
        render_slide(prs, sd, i)
    prs.save(out)
    return len(slides)
