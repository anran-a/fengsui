#!/usr/bin/env python3
"""Convert the deliverable markdown subset to a docx_create.py JSON spec."""
import json, re, sys

SRC = ["/home/hermes/soc-workspace/交付文档-20261201/src/part1.md",
       "/home/hermes/soc-workspace/交付文档-20261201/src/part2.md",
       "/home/hermes/soc-workspace/交付文档-20261201/src/part3.md"]
IMGDIR = "/home/hermes/soc-workspace/交付文档-20261201"

BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
TICK_RE = re.compile(r"`([^`]+)`")

def runs_of(text):
    """Parse **bold** inline markers into runs; strip backticks."""
    text = TICK_RE.sub(r"\1", text)
    out, pos = [], 0
    for m in BOLD_RE.finditer(text):
        if m.start() > pos:
            out.append({"text": text[pos:m.start()]})
        out.append({"text": m.group(1), "bold": True})
        pos = m.end()
    if pos < len(text):
        out.append({"text": text[pos:]})
    return out or [{"text": ""}]

def strip_inline(text):
    text = TICK_RE.sub(r"\1", text)
    return BOLD_RE.sub(r"\1", text).strip()

def parse_cell(line):
    cells = [strip_inline(c.strip()) for c in line.strip().split("|")]
    return cells[1:-1] if len(cells) > 2 else cells

blocks = []
lines = []
for p in SRC:
    with open(p, encoding="utf-8") as f:
        lines.extend(f.read().splitlines())

i, n = 0, len(lines)
first_h1 = True
while i < n:
    ln = lines[i]
    s = ln.strip()
    if not s or s == "---":
        i += 1; continue
    # image
    m = re.match(r"^!\[.*?\]\((.+?)\)\s*$", s)
    if m:
        blocks.append({"type": "image", "path": f"{IMGDIR}/{m.group(1)}", "width_mm": 168})
        i += 1; continue
    # caption
    if re.match(r"^图\s*\d+", s):
        blocks.append({"type": "paragraph", "style": "ImgCaption", "runs": runs_of(s)})
        i += 1; continue
    # headings
    if s.startswith("#### "):
        blocks.append({"type": "heading", "text": strip_inline(s[5:]), "level": 3}); i += 1; continue
    if s.startswith("### "):
        blocks.append({"type": "heading", "text": strip_inline(s[4:]), "level": 2}); i += 1; continue
    if s.startswith("## "):
        blocks.append({"type": "heading", "text": strip_inline(s[3:]), "level": 1}); i += 1; continue
    if s.startswith("# "):
        if first_h1:
            blocks.append({"type": "paragraph", "style": "DocTitle", "runs": [{"text": strip_inline(s[2:])}]})
            first_h1 = False
        else:
            blocks.append({"type": "heading", "text": strip_inline(s[2:]), "level": 1})
        i += 1; continue
    # table
    if s.startswith("|"):
        tbl = []
        while i < n and lines[i].strip().startswith("|"):
            row = parse_cell(lines[i])
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in row):
                tbl.append(row)
            i += 1
        if tbl:
            blocks.append({"type": "table", "header": tbl[0], "rows": tbl[1:], "style": "Table Grid"})
        continue
    # quote
    if s.startswith("> "):
        blocks.append({"type": "paragraph", "style": "Note", "runs": runs_of(s[2:])})
        i += 1; continue
    # code fence
    if s.startswith("```"):
        i += 1
        while i < n and not lines[i].strip().startswith("```"):
            blocks.append({"type": "paragraph", "style": "CodeBlock", "runs": [{"text": lines[i]}]})
            i += 1
        i += 1; continue
    # bullet list
    if s.startswith("- "):
        items = []
        while i < n and lines[i].strip().startswith("- "):
            items.append(strip_inline(lines[i].strip()[2:]))
            i += 1
        blocks.append({"type": "bullet_list", "items": items}); continue
    # numbered steps -> keep literal numbering as plain paragraphs
    if re.match(r"^\d+[\.、）]\s*", s):
        blocks.append({"type": "paragraph", "runs": runs_of(s)})
        i += 1; continue
    # normal paragraph
    blocks.append({"type": "paragraph", "runs": runs_of(s)})
    i += 1

# insert TOC after the meta table (first table block)
toc_at = next(k for k, b in enumerate(blocks) if b["type"] == "table") + 1
blocks[toc_at:toc_at] = [{"type": "toc"}, {"type": "page_break"}]

spec = {
    "page": {"width_mm": 210, "height_mm": 297,
             "margins_mm": {"top": 22, "bottom": 22, "left": 20, "right": 20}},
    "header": "SOC 安全运营闭环平台 · 项目交付文档",
    "footer": "天工开物团队 · 2026-12-01",
    "footer_page_numbers": True,
    "styles": [
        {"name": "DocTitle", "base": "Normal", "font": "微软雅黑", "size_pt": 20, "bold": True, "color": "1F3864"},
        {"name": "Note", "base": "Normal", "font": "宋体", "size_pt": 9.5, "color": "595959"},
        {"name": "CodeBlock", "base": "Normal", "font": "Consolas", "size_pt": 9, "color": "333333"},
        {"name": "ImgCaption", "base": "Normal", "font": "微软雅黑", "size_pt": 9, "color": "595959"},
    ],
    "blocks": blocks,
}
out = "/home/hermes/soc-workspace/交付文档-20261201/spec.json"
with open(out, "w", encoding="utf-8") as f:
    json.dump(spec, f, ensure_ascii=False)
print("blocks:", len(blocks), "tables:", sum(1 for b in blocks if b["type"] == "table"),
      "images:", sum(1 for b in blocks if b["type"] == "image"))
