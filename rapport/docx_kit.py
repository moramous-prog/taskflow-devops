# -*- coding: utf-8 -*-
"""Boîte à outils de mise en page Word pour le rapport TaskFlow."""
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = HERE / "assets"
SCREEN = ROOT / "docs" / "screenshots"
OUT = ROOT / "livrables" / "Rapport_TaskFlow_DevOps.docx"

# ------------------------------------------------------------------ palette
NAVY = RGBColor(0x0F, 0x17, 0x2A)
NAVY2 = RGBColor(0x1E, 0x29, 0x3B)
BLUE = RGBColor(0x25, 0x63, 0xEB)
BLUE_DARK = RGBColor(0x1D, 0x4E, 0xD8)
TEAL = RGBColor(0x0D, 0x94, 0x88)
TEAL_DARK = RGBColor(0x0F, 0x76, 0x6E)
AMBER = RGBColor(0xD9, 0x77, 0x06)
RED = RGBColor(0xDC, 0x26, 0x26)
MUTED = RGBColor(0x64, 0x74, 0x8B)
SLATE = RGBColor(0x94, 0xA3, 0xB8)
BODY = RGBColor(0x1E, 0x29, 0x3B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

H_NAVY = "0F172A"
H_BLUE = "2563EB"
H_TEAL = "0D9488"
H_AMBER = "D97706"
H_LIGHT_BLUE = "EFF6FF"
H_LIGHT_TEAL = "F0FDFA"
H_LIGHT_AMBER = "FFFBEB"
H_LIGHT_RED = "FEF2F2"
H_LIGHT_SLATE = "F1F5F9"
H_ZEBRA = "F8FAFC"
H_BORDER = "D9E2EC"
H_MUTED = "64748B"

BODY_FONT = "Calibri"
MONO = "Consolas"

W_CM = 17.0  # largeur utile (A4 - marges 2 cm)

FIG = 0
TAB = 0

doc = Document()


def _define_toc_style(style_id, name, size_pt, hex_color, bold, indent_cm, before_pt):
    """Définit un style intégré de sommaire (styleId Word TM1/TM2) dans styles.xml."""
    styles_el = doc.styles.element
    for old in styles_el.findall(qn("w:style")):
        if old.get(qn("w:styleId")) == style_id:
            styles_el.remove(old)
    size_hp = int(round(size_pt * 2))
    ind_tw = int(round(indent_cm / 2.54 * 1440))
    before_tw = int(round(before_pt * 20))
    tab_pos = int(round(W_CM / 2.54 * 1440))
    b_xml = "<w:b/>" if bold else '<w:b w:val="0"/>'
    xml = (
        f'<w:style {nsdecls("w")} w:type="paragraph" w:styleId="{style_id}">'
        f'<w:name w:val="{name}"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>'
        '<w:autoRedefine/><w:uiPriority w:val="39"/><w:unhideWhenUsed/>'
        "<w:pPr>"
        f'<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{tab_pos}"/></w:tabs>'
        f'<w:spacing w:before="{before_tw}" w:after="8" w:line="240" w:lineRule="auto"/>'
        f'<w:ind w:left="{ind_tw}"/><w:jc w:val="left"/>'
        "</w:pPr>"
        "<w:rPr>"
        f'<w:rFonts w:ascii="{BODY_FONT}" w:hAnsi="{BODY_FONT}" w:cs="{BODY_FONT}" '
        f'w:eastAsia="{BODY_FONT}"/>{b_xml}<w:i w:val="0"/>'
        f'<w:color w:val="{hex_color}"/>'
        f'<w:sz w:val="{size_hp}"/><w:szCs w:val="{size_hp}"/>'
        "</w:rPr></w:style>"
    )
    styles_el.append(parse_xml(xml))


# ------------------------------------------------------------------ utilitaires XML
def _set_run_fonts(run, name):
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)
    for attr in list(rfonts.attrib):
        if "Theme" in attr:
            del rfonts.attrib[attr]


def _style_fonts(style, name):
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)
    for attr in list(rfonts.attrib):
        if "Theme" in attr:
            del rfonts.attrib[attr]


def _shade(cell, hexcolor):
    tcpr = cell._tc.get_or_add_tcPr()
    for el in tcpr.findall(qn("w:shd")):
        tcpr.remove(el)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcpr.append(shd)


def _cell_margins(cell, top=45, bottom=45, left=85, right=85):
    tcpr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tcpr.append(mar)


def _table_borders(table, color=H_BORDER, sz=4):
    tblpr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblpr.append(borders)


def _table_fixed(table):
    tblpr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblpr.append(layout)


def _cell_left_border(cell, color, sz=24):
    tcpr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), str(sz))
    left.set(qn("w:space"), "0")
    left.set(qn("w:color"), color)
    borders.append(left)
    tcpr.append(borders)


def _no_borders(table):
    tblpr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tblpr.append(borders)


def _par_border_bottom(par, color=H_BORDER, sz=6, space=2):
    ppr = par._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), str(space))
    bottom.set(qn("w:color"), color)
    pbdr.append(bottom)
    ppr.append(pbdr)


def _row_props(row, header=False, cant_split=True):
    trpr = row._tr.get_or_add_trPr()
    if cant_split:
        el = OxmlElement("w:cantSplit")
        trpr.append(el)
    if header:
        el = OxmlElement("w:tblHeader")
        el.set(qn("w:val"), "true")
        trpr.append(el)


def _add_field(par, instr, placeholder="1", size=8, color=MUTED):
    def styled(run):
        run.font.size = Pt(size)
        run.font.color.rgb = color
        run.font.name = BODY_FONT
        _set_run_fonts(run, BODY_FONT)

    r1 = par.add_run()
    styled(r1)
    fc1 = OxmlElement("w:fldChar")
    fc1.set(qn("w:fldCharType"), "begin")
    r1._r.append(fc1)

    r2 = par.add_run()
    styled(r2)
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    r2._r.append(it)

    r3 = par.add_run()
    styled(r3)
    fc2 = OxmlElement("w:fldChar")
    fc2.set(qn("w:fldCharType"), "separate")
    r3._r.append(fc2)

    r4 = par.add_run(placeholder)
    styled(r4)

    r5 = par.add_run()
    styled(r5)
    fc3 = OxmlElement("w:fldChar")
    fc3.set(qn("w:fldCharType"), "end")
    r5._r.append(fc3)


# ------------------------------------------------------------------ texte
def fr_fix(text):
    text = text.replace(" %", "\u00a0%").replace(" :", "\u00a0:").replace(" ;", "\u00a0;")
    text = text.replace(" ?", "\u00a0?").replace(" !", "\u00a0!")
    text = text.replace("« ", "«\u00a0").replace(" »", "\u00a0»")
    return text


_TOKEN_RE = re.compile(r"(`[^`]+`|\*\*.+?\*\*|(?<!\*)\*(?!\*)[^*\n]+?\*)")


def _add_run(par, txt, font, size, bold, italic, color):
    run = par.add_run(txt)
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    _set_run_fonts(run, font)


def rich(par, text, size=10.0, color=BODY, bold=False, italic=False, font=BODY_FONT):
    for part in _TOKEN_RE.split(text):
        if not part:
            continue
        if part.startswith("`") and part.endswith("`") and len(part) >= 2:
            _add_run(par, part[1:-1], MONO, size - 0.7, bold, italic, NAVY2)
        elif part.startswith("**") and part.endswith("**") and len(part) >= 4:
            # Le gras peut contenir des segments de code : on analyse le contenu.
            rich(par, part[2:-2], size=size, color=color, bold=True, italic=italic, font=font)
        elif part.startswith("*") and part.endswith("*") and len(part) >= 2:
            rich(par, part[1:-1], size=size, color=color, bold=bold, italic=True, font=font)
        else:
            _add_run(par, fr_fix(part), font, size, bold, italic, color)


_ALIGN = {
    "left": WD_ALIGN_PARAGRAPH.LEFT,
    "center": WD_ALIGN_PARAGRAPH.CENTER,
    "right": WD_ALIGN_PARAGRAPH.RIGHT,
    "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
}


def par(text="", size=10.0, color=BODY, bold=False, italic=False, align="justify",
        space_before=0, space_after=4.5, line_spacing=1.07, keep_with_next=False,
        keep_together=False, left_indent=None, first_line_indent=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = _ALIGN[align]
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line_spacing
    pf.keep_with_next = keep_with_next
    pf.keep_together = keep_together
    if left_indent is not None:
        pf.left_indent = Cm(left_indent)
    if first_line_indent is not None:
        pf.first_line_indent = Cm(first_line_indent)
    if text:
        rich(p, text, size=size, color=color, bold=bold, italic=italic)
    return p


def spacer(pts=4):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = Pt(pts)
    r = p.add_run("")
    r.font.size = Pt(1)
    return p


def bullets(items, size=10.0, color=BODY, marker_color=BLUE, space_after=2.2):
    out = []
    for it in items:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.alignment = _ALIGN["justify"]
        pf.left_indent = Cm(0.55)
        pf.first_line_indent = Cm(-0.42)
        pf.space_before = Pt(0)
        pf.space_after = Pt(space_after)
        pf.line_spacing = 1.05
        r = p.add_run("•\u00a0\u00a0")
        r.font.name = BODY_FONT
        r.font.size = Pt(size)
        r.font.bold = True
        r.font.color.rgb = marker_color
        _set_run_fonts(r, BODY_FONT)
        rich(p, it, size=size, color=color)
        out.append(p)
    return out


def numbered(items, size=10.0, color=BODY, number_color=BLUE, space_after=2.4):
    """Liste numérotée avec des numéros colorés (1., 2., ...)."""
    out = []
    for i, it in enumerate(items, 1):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.alignment = _ALIGN["justify"]
        pf.left_indent = Cm(0.62)
        pf.first_line_indent = Cm(-0.52)
        pf.space_before = Pt(0)
        pf.space_after = Pt(space_after)
        pf.line_spacing = 1.05
        r = p.add_run(f"{i}.\u00a0\u00a0")
        r.font.name = BODY_FONT
        r.font.size = Pt(size)
        r.font.bold = True
        r.font.color.rgb = number_color
        _set_run_fonts(r, BODY_FONT)
        rich(p, it, size=size, color=color)
        out.append(p)
    return out


# ------------------------------------------------------------------ titres
def h1(text):
    p = doc.add_paragraph(style="Heading 1")
    p.add_run(text)
    return p


def h2(text):
    p = doc.add_paragraph(style="Heading 2")
    p.add_run(text)
    return p


def front_title(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(10)
    pf.keep_with_next = True
    r = p.add_run(text)
    r.font.name = BODY_FONT
    r.font.size = Pt(20)
    r.font.bold = True
    r.font.color.rgb = NAVY
    _set_run_fonts(r, BODY_FONT)
    _par_border_bottom(p, color=H_BORDER, sz=10, space=4)
    return p


def page_break():
    doc.add_page_break()


# ------------------------------------------------------------------ figures / tableaux
def _resolve(path):
    s = str(path)
    if s.startswith("shot:"):
        return SCREEN / s[5:]
    return ASSETS / s


def _figure_caption(caption):
    global FIG
    FIG += 1
    caption = caption.replace("`", "")
    cap = doc.add_paragraph()
    cpf = cap.paragraph_format
    cpf.alignment = _ALIGN["center"]
    cpf.space_before = Pt(1)
    cpf.space_after = Pt(7)
    cpf.line_spacing = 1.03
    cpf.keep_together = True
    r1 = cap.add_run(f"Figure {FIG} — ")
    r1.font.name = BODY_FONT
    r1.font.size = Pt(8.3)
    r1.font.bold = True
    r1.font.color.rgb = BLUE_DARK
    _set_run_fonts(r1, BODY_FONT)
    r2 = cap.add_run(caption)
    r2.font.name = BODY_FONT
    r2.font.size = Pt(8.3)
    r2.font.italic = True
    r2.font.color.rgb = MUTED
    _set_run_fonts(r2, BODY_FONT)
    return FIG


def figure(filename, width_cm, caption, space_before=5):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = _ALIGN["center"]
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(1)
    pf.keep_with_next = True
    p.add_run().add_picture(str(_resolve(filename)), width=Cm(width_cm))
    return _figure_caption(caption)


def figure_pair(left, right, width_cm, caption, gap_cm=0.22, space_before=5):
    """Deux captures côte à côte, avec une seule légende numérotée."""
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _table_fixed(table)
    _no_borders(table)
    cell_w = (width_cm - gap_cm) / 2
    for i, (name, cell) in enumerate(zip((left, right), table.rows[0].cells)):
        cell.width = Cm(cell_w)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        _cell_margins(cell, top=0, bottom=0, left=40 if i == 0 else 55, right=55 if i == 0 else 40)
        p = cell.paragraphs[0]
        p.paragraph_format.alignment = _ALIGN["center"]
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(_resolve(name)), width=Cm(cell_w - 0.28))
    for i, w in enumerate((cell_w, cell_w)):
        table.columns[i].width = Cm(w)
    _row_props(table.rows[0], cant_split=True)
    return _figure_caption(caption)


def table_caption(text):
    global TAB
    TAB += 1
    text = text.replace("`", "")
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(5)
    pf.space_after = Pt(2.5)
    pf.keep_with_next = True
    pf.line_spacing = 1.03
    r1 = p.add_run(f"Tableau {TAB} — ")
    r1.font.name = BODY_FONT
    r1.font.size = Pt(8.8)
    r1.font.bold = True
    r1.font.color.rgb = BLUE_DARK
    _set_run_fonts(r1, BODY_FONT)
    r2 = p.add_run(text)
    r2.font.name = BODY_FONT
    r2.font.size = Pt(8.8)
    r2.font.bold = True
    r2.font.color.rgb = NAVY
    _set_run_fonts(r2, BODY_FONT)
    return TAB


def make_table(headers, rows, widths, font_size=8.0, align=None,
               header_fill=H_NAVY, zebra=True, first_col_bold=False,
               header_font_size=None, row_height_cm=None, keep_together=None):
    ncols = len(headers)
    align = align or ["l"] + ["c"] * (ncols - 1)
    align = [{"l": "left", "c": "center", "r": "right"}.get(a, a) for a in align]
    table = doc.add_table(rows=1 + len(rows), cols=ncols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _table_fixed(table)
    _table_borders(table, color=H_BORDER, sz=4)
    hsize = header_font_size or font_size

    def fill_cell(cell, text, i, is_header=False, row_idx=0):
        cell.width = Cm(widths[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        _cell_margins(cell, top=42, bottom=42, left=80, right=80)
        p = cell.paragraphs[0]
        pf = p.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        pf.alignment = _ALIGN[align[i]]
        if is_header:
            _shade(cell, header_fill)
            rich(p, text, size=hsize, color=WHITE, bold=True)
        else:
            if zebra and row_idx % 2 == 1:
                _shade(cell, H_ZEBRA)
            rich(p, text, size=font_size, color=BODY,
                 bold=(first_col_bold and i == 0))

    hdr = table.rows[0]
    _row_props(hdr, header=True)
    if row_height_cm:
        hdr.height = Cm(row_height_cm)
        hdr.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    for i, htxt in enumerate(headers):
        fill_cell(hdr.cells[i], htxt, i, is_header=True)
    for ridx, row in enumerate(rows):
        tr = table.rows[ridx + 1]
        _row_props(tr, header=False)
        for i, val in enumerate(row):
            fill_cell(tr.cells[i], str(val), i, is_header=False, row_idx=ridx)
    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)
    keep = (len(rows) <= 8) if keep_together is None else keep_together
    if keep:
        for tr in table.rows[:-1]:
            for cell in tr.cells:
                for para in cell.paragraphs:
                    para.paragraph_format.keep_with_next = True
    elif len(table.rows) >= 3:
        for tr in table.rows[:2]:
            for cell in tr.cells:
                for para in cell.paragraphs:
                    para.paragraph_format.keep_with_next = True
    spacer(4)
    return table


def callout(title, text="", fill=H_LIGHT_BLUE, accent=H_BLUE, title_color=None,
            text_color=BODY, size=9.3, note=None, note_color=H_MUTED):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _table_fixed(table)
    _no_borders(table)
    cell = table.rows[0].cells[0]
    cell.width = Cm(W_CM)

    def _rgb(value):
        return value if isinstance(value, RGBColor) else RGBColor.from_string(value)

    _shade(cell, fill)
    _cell_left_border(cell, accent, sz=24)
    _cell_margins(cell, top=85, bottom=85, left=160, right=140)
    p = cell.paragraphs[0]
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(2.5 if text else 0)
    pf.line_spacing = 1.04
    rich(p, title, size=8.6, color=_rgb(title_color or accent), bold=True)
    if text:
        for i, chunk in enumerate(text.split("\n")):
            tp = cell.add_paragraph()
            tpf = tp.paragraph_format
            tpf.space_before = Pt(0)
            tpf.space_after = Pt(1.5)
            tpf.line_spacing = 1.07
            tpf.alignment = _ALIGN["justify"]
            rich(tp, chunk, size=size, color=text_color)
    if note:
        np_ = cell.add_paragraph()
        np_.paragraph_format.space_before = Pt(1.5)
        np_.paragraph_format.space_after = Pt(0)
        r = np_.add_run(note)
        r.font.name = BODY_FONT
        r.font.size = Pt(8.2)
        r.font.italic = True
        r.font.color.rgb = RGBColor.from_string(note_color)
        _set_run_fonts(r, BODY_FONT)
    table.columns[0].width = Cm(W_CM)
    _row_props(table.rows[0], cant_split=True)
    spacer(6)
    return cell


def code_block(lines, label=None, size=7.5):
    if label:
        lp = doc.add_paragraph()
        lp.paragraph_format.space_before = Pt(2)
        lp.paragraph_format.space_after = Pt(1.5)
        lp.paragraph_format.keep_with_next = True
        r = lp.add_run(label)
        r.font.name = BODY_FONT
        r.font.size = Pt(8.2)
        r.font.bold = True
        r.font.color.rgb = MUTED
        _set_run_fonts(r, BODY_FONT)
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _table_fixed(table)
    _table_borders(table, color=H_BORDER, sz=4)
    cell = table.rows[0].cells[0]
    cell.width = Cm(W_CM)
    _shade(cell, "F8FAFC")
    _cell_margins(cell, top=80, bottom=80, left=140, right=110)
    first = True
    for line in lines:
        p = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        pf = p.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        fixed = re.sub(r"^( +)", lambda m: "\u00a0" * len(m.group(1)), line)
        r = p.add_run(fixed)
        r.font.name = MONO
        r.font.size = Pt(size)
        r.font.color.rgb = NAVY2
        _set_run_fonts(r, MONO)
    table.columns[0].width = Cm(W_CM)
    _row_props(table.rows[0], cant_split=True)
    spacer(3)
    return table


def key_cards(cards):
    """cards = [(valeur, libellé, couleur_RGB, fond_hex), ...] (4 max)."""
    n = len(cards)
    table = doc.add_table(rows=1, cols=n)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _table_fixed(table)
    _no_borders(table)
    w = W_CM / n - 0.12
    for i, (val, lab, color, fill) in enumerate(cards):
        cell = table.rows[0].cells[i]
        cell.width = Cm(w)
        _shade(cell, fill)
        _cell_margins(cell, top=75, bottom=75, left=110, right=80)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(val)
        r.font.name = BODY_FONT
        r.font.size = Pt(16)
        r.font.bold = True
        r.font.color.rgb = color
        _set_run_fonts(r, BODY_FONT)
        p2 = cell.add_paragraph()
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(0)
        p2.paragraph_format.line_spacing = 1.0
        r2 = p2.add_run(lab)
        r2.font.name = BODY_FONT
        r2.font.size = Pt(8)
        r2.font.color.rgb = MUTED
        _set_run_fonts(r2, BODY_FONT)
        table.columns[i].width = Cm(w)
    _row_props(table.rows[0], cant_split=True)
    spacer(5)
    return table


def add_toc_field():
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(4)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.12

    r1 = p.add_run()
    r1.font.size = Pt(10.5)
    fc1 = OxmlElement("w:fldChar")
    fc1.set(qn("w:fldCharType"), "begin")
    r1._r.append(fc1)

    r2 = p.add_run()
    r2.font.size = Pt(10.5)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-2" \\h \\z \\u '
    r2._r.append(instr)

    r3 = p.add_run()
    r3.font.size = Pt(10.5)
    fc2 = OxmlElement("w:fldChar")
    fc2.set(qn("w:fldCharType"), "separate")
    r3._r.append(fc2)

    r4 = p.add_run("Table des matières — mettre à jour le champ (F9).")
    r4.font.name = BODY_FONT
    r4.font.size = Pt(10.5)
    r4.font.color.rgb = MUTED
    _set_run_fonts(r4, BODY_FONT)

    r5 = p.add_run()
    r5.font.size = Pt(10.5)
    fc3 = OxmlElement("w:fldChar")
    fc3.set(qn("w:fldCharType"), "end")
    r5._r.append(fc3)
    return p


def heading_border(style, color=H_BORDER, sz=8):
    ppr = style.element.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color)
    pbdr.append(bottom)
    ppr.append(pbdr)


def setup_document():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(2.0)
    sec.top_margin = Cm(1.75)
    sec.bottom_margin = Cm(1.65)
    sec.header_distance = Cm(0.8)
    sec.footer_distance = Cm(0.8)
    sec.different_first_page_header_footer = True

    st = doc.styles["Normal"]
    st.font.name = BODY_FONT
    st.font.size = Pt(10.0)
    st.font.color.rgb = BODY
    _style_fonts(st, BODY_FONT)
    st.paragraph_format.space_after = Pt(4.5)
    st.paragraph_format.line_spacing = 1.07

    h1s = doc.styles["Heading 1"]
    h1s.font.name = BODY_FONT
    h1s.font.size = Pt(15.0)
    h1s.font.bold = True
    h1s.font.color.rgb = NAVY
    _style_fonts(h1s, BODY_FONT)
    h1s.paragraph_format.space_before = Pt(12)
    h1s.paragraph_format.space_after = Pt(6)
    h1s.paragraph_format.line_spacing = 1.0
    h1s.paragraph_format.keep_with_next = True
    h1s.paragraph_format.page_break_before = False
    heading_border(h1s, color=H_BORDER, sz=8)

    h2s = doc.styles["Heading 2"]
    h2s.font.name = BODY_FONT
    h2s.font.size = Pt(11.6)
    h2s.font.bold = True
    h2s.font.color.rgb = BLUE_DARK
    _style_fonts(h2s, BODY_FONT)
    h2s.paragraph_format.space_before = Pt(9)
    h2s.paragraph_format.space_after = Pt(3)
    h2s.paragraph_format.line_spacing = 1.0
    h2s.paragraph_format.keep_with_next = True

    _define_toc_style("TM1", "toc 1", 9.4, "0F172A", True, 0.0, 2.4)
    _define_toc_style("TM2", "toc 2", 8.7, "1E293B", False, 0.45, 0.0)

    # ---- en-tête (pages hors couverture)
    hdr = sec.header
    hp = hdr.paragraphs[0]
    hp.paragraph_format.space_after = Pt(0)
    hp.paragraph_format.tab_stops.add_tab_stop(Cm(W_CM), WD_TAB_ALIGNMENT.RIGHT)
    r = hp.add_run("TaskFlow — Rapport de projet · Ingénierie DevOps")
    r.font.name = BODY_FONT
    r.font.size = Pt(8)
    r.font.color.rgb = MUTED
    _set_run_fonts(r, BODY_FONT)
    r = hp.add_run("\tMaster IGov · 2026-2027")
    r.font.name = BODY_FONT
    r.font.size = Pt(8)
    r.font.color.rgb = MUTED
    _set_run_fonts(r, BODY_FONT)
    _par_border_bottom(hp, color=H_BORDER, sz=4, space=3)

    # ---- pied de page
    ftr = sec.footer
    fp = ftr.paragraphs[0]
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)
    fp.paragraph_format.tab_stops.add_tab_stop(Cm(W_CM), WD_TAB_ALIGNMENT.RIGHT)
    r = fp.add_run("Chaîne DevOps complète : Git, CI/CD, Docker et déploiement automatisé")
    r.font.name = BODY_FONT
    r.font.size = Pt(8)
    r.font.color.rgb = MUTED
    _set_run_fonts(r, BODY_FONT)
    r = fp.add_run("\tPage ")
    r.font.name = BODY_FONT
    r.font.size = Pt(8)
    r.font.color.rgb = MUTED
    _set_run_fonts(r, BODY_FONT)
    _add_field(fp, "PAGE", "2")
    r = fp.add_run(" sur ")
    r.font.name = BODY_FONT
    r.font.size = Pt(8)
    r.font.color.rgb = MUTED
    _set_run_fonts(r, BODY_FONT)
    _add_field(fp, "NUMPAGES", "24")

    cp = doc.core_properties
    cp.title = "TaskFlow — Rapport de projet Ingénierie DevOps"
    cp.subject = "Chaîne DevOps complète : Git, CI/CD, Docker, GHCR et déploiement continu"
    cp.author = "moramous-prog"
    cp.keywords = "DevOps, CI/CD, Git, GitHub Actions, Docker, Docker Compose, GHCR, Trivy, FastAPI, PostgreSQL, runner self-hosted"
    cp.comments = "Rapport généré à partir du code source, des journaux de pipeline et des captures du projet TaskFlow."
    return doc
