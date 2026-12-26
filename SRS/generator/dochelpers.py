"""Shared python-docx helpers (same look as the SRS)."""
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = RGBColor(0x1F, 0x3A, 0x5F)
doc = None


def new_doc():
    global doc
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(2.3))
    st = doc.styles
    st["Normal"].font.name = "Calibri"
    st["Normal"].font.size = Pt(11)
    st["Normal"].element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    st["Normal"].paragraph_format.space_after = Pt(6)
    st["Normal"].paragraph_format.line_spacing = 1.15
    for lvl, size in ((1, 16), (2, 13), (3, 11.5)):
        s = st[f"Heading {lvl}"]
        s.font.name, s.font.size, s.font.bold, s.font.color.rgb = "Calibri", Pt(size), True, NAVY
        rf = s.element.rPr.rFonts
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(a), "Calibri")
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if rf.get(qn(a)) is not None:
                del rf.attrib[qn(a)]
        s.paragraph_format.space_before = Pt(16 if lvl == 1 else 12)
        s.paragraph_format.space_after = Pt(6)
        s.paragraph_format.keep_with_next = True
    return doc


def H(text, level=1):
    return doc.add_heading(text, level)


def _runs(p, text, bold=False, italic=False, size=None):
    for i, part in enumerate(text.split("**")):
        if part:
            r = p.add_run(part)
            r.bold = bold or (i % 2 == 1)
            r.italic = italic
            if size:
                r.font.size = Pt(size)


def P(text="", bold=False, italic=False, align=None, size=None, after=None):
    p = doc.add_paragraph()
    _runs(p, text, bold, italic, size)
    if align is not None:
        p.alignment = align
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def BUL(items, style="List Bullet"):
    for it in items:
        p = doc.add_paragraph(style=style)
        _runs(p, it)
        p.paragraph_format.space_after = Pt(2)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def _fill(cell, val, size):
    cell.text = ""
    lines = val if isinstance(val, list) else [val]
    for li, line in enumerate(lines):
        para = cell.paragraphs[0] if li == 0 else cell.add_paragraph()
        para.paragraph_format.space_after = Pt(1)
        _runs(para, line, size=size)


def TABLE(headers, rows, widths, size=9.5):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold, r.font.size = True, Pt(size)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, "1F3A5F")
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trPr.append(th)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            _fill(cells[i], val, size)
            if ri % 2 == 1:
                shade(cells[i], "EEF3F8")
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def KV(pairs, w1=4.0, w2=12.4, title=None):
    t = doc.add_table(rows=0, cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    if title:
        c = t.add_row().cells
        m = c[0].merge(c[1])
        m.text = ""
        r = m.paragraphs[0].add_run(title)
        r.bold, r.font.size = True, Pt(10.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(m, "1F3A5F")
    for k, v in pairs:
        cells = t.add_row().cells
        cells[0].text = ""
        r = cells[0].paragraphs[0].add_run(k)
        r.bold, r.font.size = True, Pt(9.5)
        shade(cells[0], "DCE6F1")
        _fill(cells[1], v, 9.5)
    t.columns[0].width, t.columns[1].width = Cm(w1), Cm(w2)
    for row in t.rows:
        cs = OxmlElement("w:cantSplit")
        cs.set(qn("w:val"), "true")
        row._tr.get_or_add_trPr().append(cs)
        row.cells[0].width, row.cells[-1].width = Cm(w1), Cm(w2)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def _field(paragraph, instr, placeholder):
    def fc(kind):
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), kind)
        return e
    r = paragraph.add_run()
    r._r.append(fc("begin"))
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instr
    r._r.append(it)
    r._r.append(fc("separate"))
    t = OxmlElement("w:t")
    t.text = placeholder
    paragraph.add_run()._r.append(t)
    paragraph.add_run()._r.append(fc("end"))


def title_page(title, subtitle, lines):
    for _ in range(6):
        P()
    P(title, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=24, after=6)
    P("Automated Exam Proctoring System", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=18, after=4)
    P(subtitle, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
    for _ in range(4):
        P()
    for ln in lines:
        P(ln, align=WD_ALIGN_PARAGRAPH.CENTER, size=12, after=2)
    page_break()


def toc():
    H("Table of Contents", 1)
    _field(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u', "Right-click and choose Update Field to build the table of contents.")
    page_break()


def finish(path, header_text):
    sec = doc.sections[0]
    sec.different_first_page_header_footer = True
    hp = sec.header.paragraphs[0]
    hp.text = header_text
    hp.runs[0].font.size = Pt(8.5)
    hp.runs[0].font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.add_run("Page ").font.size = Pt(9)
    _field(fp, "PAGE", "1")
    uf = OxmlElement("w:updateFields")
    uf.set(qn("w:val"), "true")
    doc.settings.element.append(uf)
    doc.save(path)
    print("saved", path)
