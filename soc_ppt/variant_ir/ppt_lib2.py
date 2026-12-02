# -*- coding: utf-8 -*-
"""全新亮色模板渲染引擎（含入场动画 + 页面切换）
风格：白底 · 科技蓝 #0F62FE · 步骤徽章 · 图片证据
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
import copy

# ---- 调色板（全新亮色体系）----
BG    = "FFFFFF"
INK   = "0A2540"    # 主文字
SUB   = "475467"    # 次文字
FAINT = "98A2B3"
ACC   = "1E3A8A"    # 主色 蓝
ACC2  = "059669"    # 辅色 绿
WARN  = "DC2626"    # 橙
PANEL = "F8F9F5"    # 浅灰面板
PANEL2= "F0F0F0"    # 浅蓝面板
CODE  = "0D1117"    # 代码底
LINE  = "E0E0E0"
FONT  = "微软雅黑"

PW, PH = 13.333, 7.5
MX = 0.6
CW = PW - 2*MX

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
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(0); tf.margin_top = tf.margin_bottom = Emu(0)
    tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'c': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(lines, tuple): lines = [lines]
    if isinstance(lines, str): lines = [(lines, 14, INK, False)]
    for i, (txt, size, color, bold) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]
        p.space_after = Pt(sp)
        r = p.add_run(); r.text = txt
        _set_font(r, size, color, bold)
    return tb

def add_shape(slide, st, x, y, w, h, fill=None, line=None, text=None,
              size=12, tc=INK, bold=False, align='c'):
    sp = slide.shapes.add_shape(
        {'r': MSO_SHAPE.ROUNDED_RECTANGLE, 's': MSO_SHAPE.RECTANGLE,
         'o': MSO_SHAPE.OVAL, 'ch': MSO_SHAPE.CHEVRON,
         'ar': MSO_SHAPE.RIGHT_ARROW}[st],
        Inches(x), Inches(y), Inches(w), Inches(h))
    if fill: sp.fill.solid(); sp.fill.fore_color.rgb = _rgb(fill)
    else: sp.fill.background()
    if line: sp.line.color.rgb = _rgb(line); sp.line.width = Pt(1)
    else: sp.line.fill.background()
    sp.shadow.inherit = False
    if text:
        tf = sp.text_frame; tf.word_wrap = True
        tf.margin_left = tf.margin_right = Inches(0.08)
        tf.margin_top = tf.margin_bottom = Inches(0.03)
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        for i, ln in enumerate(text.split("\n")):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER}[align]
            p.space_after = Pt(2)
            r = p.add_run(); r.text = ln
            _set_font(r, size, tc, bold)
    return sp

def add_pic(slide, path, x, y, w=None, h=None):
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y),
        width=Inches(w) if w else None, height=Inches(h) if h else None)
    pic.line.color.rgb = _rgb(LINE); pic.line.width = Pt(1.2)
    return pic

# ---- 页面骨架 ----
def page_frame(slide, page_no, total, footer_text):
    add_shape(slide, 's', 0, 0, PW, 0.12, fill=ACC)                      # 顶部色条
    add_text(slide, MX, PH-0.42, 8, 0.3, [(footer_text, 9, FAINT, False)])
    add_text(slide, PW-MX-1.2, PH-0.42, 1.2, 0.3,
             [(f"{page_no:02d} / {total}", 10, FAINT, False)], align='r')

def header(slide, badge, title, sub=None):
    if badge:
        add_shape(slide, 'r', MX, 0.42, 1.35, 0.42, fill=ACC, text=badge,
                  size=13, tc="FFFFFF", bold=True)
        tx = MX + 1.55
    else:
        tx = MX
    add_text(slide, tx, 0.38, CW-(tx-MX), 0.6, [(title, 25, INK, True)])
    if sub:
        add_text(slide, tx, 0.98, CW-(tx-MX), 0.35, [(sub, 12.5, SUB, False)])
    add_shape(slide, 's', MX, 1.32, CW, 0.02, fill=LINE)

def footer_text_of(sd):
    return sd.get('footer', "天工开物 · SOC 智能安全运营闭环平台")

# ---- 动画注入（入场淡入 + 页面淡切）----
_TRANS = ('<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
          'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" spd="med">'
          '<p:fade/></p:transition>')

def _click_group(ids, ctr):
    g = []
    for spid in ids:
        a, b, d, e = next(ctr), next(ctr), next(ctr), next(ctr)
        c = next(ctr)
        g.append(f'''<p:par><p:cTn id="{a}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="clickEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:set><p:cBhvr><p:cTn id="{b}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set><p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{c}" dur="500"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect></p:childTnLst></p:cTn></p:par>''')
    inner = "".join(g)
    a, b = next(ctr), next(ctr)
    return f'''<p:par><p:cTn id="{a}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="{b}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{inner}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>'''

def add_animations(slide, spid_groups):
    """spid_groups: [[spid,...]每组单击淡入, ...]"""
    if not spid_groups:
        return
    sld = slide._element
    if sld.find(qn('p:timing')) is not None:
        return
    import itertools
    counter = itertools.count(3)
    groups = "".join(_click_group(g, counter) for g in spid_groups)
    timing_xml = (f'''<p:timing xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{groups}</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>''')
    trans = etree.fromstring(_TRANS)
    tim = etree.fromstring(timing_xml)
    sld.append(trans)
    sld.append(tim)

# ---- 渲染入口 ----
def render_slide(prs, sd, idx, total):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = _rgb(sd.get('bg', BG))
    page_frame(slide, idx, total, footer_text_of(sd))
    groups = {}                      # anim_group -> [spid,...]（保持插入序）
    def reg(shape_ids, g):
        if not shape_ids: return
        key = g if g is not None else f"__auto{len(groups)}"
        groups.setdefault(key, []).extend(shape_ids)
    for el in sd.get('els', []):
        k = el['k']
        shape_ids = []
        if k == 't':
            tb = add_text(slide, el['x'], el['y'], el['w'], el.get('h', 0.5),
                     el['ls'], align=el.get('a', 'l'), anchor=el.get('an', 't'),
                     sp=el.get('sp', 4))
            shape_ids = [tb.shape_id]
        elif k == 'p':
            sp = add_shape(slide, 'r', el['x'], el['y'], el['w'], el['h'],
                      fill=el.get('f', PANEL), line=el.get('ln'))
            shape_ids = [sp.shape_id]
        elif k == 'chip':
            sp = add_shape(slide, 'r', el['x'], el['y'], el['w'], el['h'],
                      fill=el['f'], text=el['t'], size=el.get('s', 12),
                      tc=el.get('tc', INK), bold=el.get('b', True),
                      align=el.get('a', 'c'))
            shape_ids = [sp.shape_id]
        elif k == 'img':
            pic = add_pic(slide, el['path'], el['x'], el['y'],
                          w=el.get('w'), h=el.get('h'))
            shape_ids = [pic.shape_id]
        elif k == 'tbl':
            gf = add_table(slide, el)
            shape_ids = [gf.shape_id]
        elif k == 'chev':
            items = el['items']; n = len(items); gap = 0.08
            each = (el['w'] - gap*(n-1)) / n
            for i, txt in enumerate(items):
                cx = el['x'] + i*(each+gap)
                sp = add_shape(slide, 'ch', cx, el['y'], each, el['h'],
                          fill=el.get('f', ACC), text=txt, size=el.get('s', 12),
                          tc=el.get('tc', "FFFFFF"), bold=True)
                shape_ids.append(sp.shape_id)
        reg(shape_ids, el.get('anim_group'))
    if groups:
        add_animations(slide, list(groups.values()))
    if sd.get('notes'):
        slide.notes_slide.notes_text_frame.text = sd['notes']
    return slide

def add_table(slide, el):
    cw = el['cw']; rows = el['rows']
    ncol = len(rows[0])
    gf = slide.shapes.add_table(len(rows), ncol, Inches(el['x']), Inches(el['y']),
        Inches(sum(cw)), Inches(el.get('rh', 0.5)*len(rows)))
    tbl = gf.table
    for j, w in enumerate(cw): tbl.columns[j].width = Inches(w)
    hc = el.get('hc', ACC)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(el.get('rh', 0.5))
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = _rgb(hc if i == 0 else (PANEL if i % 2 else "FFFFFF"))
            tf = cell.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
            r = p.add_run(); r.text = str(val)
            _set_font(r, el.get('hfs', 12) if i == 0 else el.get('fs', 11.5),
                      "FFFFFF" if i == 0 else INK, i == 0)
    return gf
