#!/usr/bin/env python3
"""Post-process fonts (CJK eastAsia) for the deliverable docx."""
from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

DOC = "/home/hermes/soc-workspace/交付文档-20261201/SOC安全运营闭环-项目交付文档.docx"
doc = Document(DOC)

def set_ea(style, ea):
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rf)
    rf.set(qn("w:eastAsia"), ea)

plan = {
    # style: (ascii, eastasia, size_pt or None, bold or None, color or None)
    "Normal":     ("Calibri", "宋体", 10.5, None, None),
    "DocTitle":   ("微软雅黑", "微软雅黑", None, None, None),
    "Note":       ("Calibri", "宋体", None, None, None),
    "CodeBlock":  ("Consolas", "宋体", None, None, None),
    "ImgCaption": ("微软雅黑", "微软雅黑", None, None, None),
    "Heading 1":  ("微软雅黑", "微软雅黑", 15, True, "1F3864"),
    "Heading 2":  ("微软雅黑", "微软雅黑", 12.5, True, "2E5496"),
    "Heading 3":  ("微软雅黑", "微软雅黑", 11, True, "404040"),
}
for name, (ascii_f, ea, size, bold, color) in plan.items():
    try:
        st = doc.styles[name]
    except KeyError:
        print("skip (missing):", name); continue
    st.font.name = ascii_f
    set_ea(st, ea)
    if size: st.font.size = Pt(size)
    if bold is not None: st.font.bold = bold
    if color: st.font.color.rgb = RGBColor.from_string(color)

doc.save(DOC)
print("fonts patched OK")
