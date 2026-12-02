"""Render reports/REDTEAM_REPORT.md to a PDF with reportlab (small Markdown subset).

  /usr/bin/python3 scripts/report_pdf.py reports/REDTEAM_REPORT.md reports/REDTEAM_REPORT.pdf
"""
import re
import sys
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

SIZE = 9.6
base = ParagraphStyle("b", fontName="Times-Roman", fontSize=SIZE, leading=SIZE * 1.22, alignment=TA_LEFT, spaceAfter=3)
h1 = ParagraphStyle("h1", parent=base, fontName="Times-Bold", fontSize=15, leading=18, spaceAfter=2)
h2 = ParagraphStyle("h2", parent=base, fontName="Times-Bold", fontSize=11.5, leading=14, spaceBefore=5, spaceAfter=3)
quote = ParagraphStyle("q", parent=base, leftIndent=14, textColor=colors.HexColor("#333333"), spaceAfter=1)
bullet = ParagraphStyle("li", parent=base, leftIndent=12, bulletIndent=2, spaceAfter=1.5)
small = ParagraphStyle("s", parent=base, fontSize=SIZE - 0.6, leading=(SIZE - 0.6) * 1.2)


def inline(t: str) -> str:
    t = escape(t)
    t = re.sub(r"`([^`]+)`", r'<font face="Courier" size="8.4">\1</font>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)
    return t


def build(md: str):
    out, lines, i = [], md.splitlines(), 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("# "):
            out.append(Paragraph(inline(ln[2:]), h1))
        elif ln.startswith("## "):
            out.append(Paragraph(inline(ln[3:]), h2))
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip("|").split("|")]
                if not all(set(c) <= set("-: ") for c in cells):
                    rows.append([Paragraph(inline(c), small) for c in cells])
                i += 1
            t = Table(rows, colWidths=[2.3 * inch] + [1.35 * inch] * (len(rows[0]) - 1), hAlign="LEFT")
            t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
                                   ("LINEBELOW", (0, -1), (-1, -1), 0.4, colors.grey),
                                   ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
            out += [t, Spacer(1, 4)]
            continue
        elif ln.startswith("> "):
            out.append(Paragraph(inline(ln[2:]), quote))
        elif ln.startswith("- "):
            out.append(Paragraph(inline(ln[2:]), bullet, bulletText="•"))
        elif re.match(r"\d+\. ", ln):
            n, rest = ln.split(". ", 1)
            out.append(Paragraph(inline(rest), bullet, bulletText=f"{n}."))
        elif ln.strip():
            out.append(Paragraph(inline(ln), base))
        i += 1
    return out


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    doc = SimpleDocTemplate(dst, pagesize=letter, leftMargin=0.7 * inch, rightMargin=0.7 * inch,
                            topMargin=0.6 * inch, bottomMargin=0.6 * inch,
                            title="Red-Team Report: Refund Agent", author="Mincheng Li")
    doc.build(build(open(src, encoding="utf-8").read()))
