#!/usr/bin/env python3
"""RL-H7-01: Export reports/sprint1/sprint1_report.md (+ verified figures) to a clean A4 PDF
at reports/sprint1/sprint1_report.pdf using ReportLab with full Unicode math font support
(DejaVuSans / DejaVuSansMono via matplotlib bundled TTFs, falling back to Helvetica/Courier).
"""
from __future__ import annotations

import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    Image,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
MD_PATH = ROOT / "reports" / "sprint1" / "sprint1_report.md"
PDF_PATH = ROOT / "reports" / "sprint1" / "sprint1_report.pdf"


def _register_fonts() -> tuple[str, str, str, str]:
    """Register Unicode-complete DejaVuSans + DejaVuSansMono fonts if available."""
    ttf_dirs = []
    try:
        import matplotlib

        ttf_dirs.append(Path(matplotlib.get_data_path()) / "fonts" / "ttf")
    except Exception:
        pass
    ttf_dirs.extend(
        [
            Path("/usr/share/fonts/truetype/dejavu"),
            Path("/usr/share/fonts/TTF"),
            Path(r"C:\Windows\Fonts"),
        ]
    )
    for d in ttf_dirs:
        req = [
            "DejaVuSans.ttf",
            "DejaVuSans-Bold.ttf",
            "DejaVuSans-Oblique.ttf",
            "DejaVuSans-BoldOblique.ttf",
            "DejaVuSansMono.ttf",
        ]
        if all((d / f).is_file() for f in req):
            pdfmetrics.registerFont(TTFont("DejaVuSans", str(d / "DejaVuSans.ttf")))
            pdfmetrics.registerFont(TTFont("DejaVuSans-Bold", str(d / "DejaVuSans-Bold.ttf")))
            pdfmetrics.registerFont(TTFont("DejaVuSans-Oblique", str(d / "DejaVuSans-Oblique.ttf")))
            pdfmetrics.registerFont(
                TTFont("DejaVuSans-BoldOblique", str(d / "DejaVuSans-BoldOblique.ttf"))
            )
            pdfmetrics.registerFont(TTFont("DejaVuSansMono", str(d / "DejaVuSansMono.ttf")))
            registerFontFamily(
                "DejaVuSans",
                normal="DejaVuSans",
                bold="DejaVuSans-Bold",
                italic="DejaVuSans-Oblique",
                boldItalic="DejaVuSans-BoldOblique",
            )
            return ("DejaVuSans", "DejaVuSans-Bold", "DejaVuSans-Oblique", "DejaVuSansMono")
    return ("Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Courier")


FONT_REG, FONT_BOLD, FONT_ITAL, FONT_MONO = _register_fonts()


def _latex_math_to_rl(inner: str) -> str:
    """Convert inline/display LaTeX math into clean Unicode + ReportLab sub/sup markup."""
    s = inner.strip()
    # Multi-character command replacements first
    repl = [
        (r"\operatorname{softmax}", "softmax"),
        (r"\operatorname{Var}", "Var"),
        (r"\tilde{A}", "Ã"),
        (r"\mathcal{R}", "R"),
        (r"\mathcal{L}", "L"),
        (r"\ldots", "…"),
        (r"\dots", "…"),
        (r"\qquad", "   "),
        (r"\quad", "  "),
        (r"\le", "≤"),
        (r"\ge", "≥"),
        (r"\pm", "±"),
        (r"\times", "×"),
        (r"\to", "→"),
        (r"\odot", "⊙"),
        (r"\cdot", "·"),
        (r"\approx", "≈"),
        (r"\neq", "≠"),
        (r"\alpha", "α"),
        (r"\ell", "ℓ"),
        (r"\Delta", "Δ"),
        (r"\sigma", "σ"),
        (r"\lambda", "λ"),
        (r"\theta", "θ"),
        (r"\phi", "φ"),
        (r"\in", "∈"),
        (r"\subset", "⊂"),
        (r"\|", "‖"),
        (r"\{", "\x01LBRACE\x01"),
        (r"\}", "\x01RBRACE\x01"),
        (r"{,}", ","),
        (r"\%", "%"),
        (r"\Big", ""),
        (r"\big", ""),
        (r"\!", ""),
        (r"\,", " "),
        (r"\;", " "),
    ]
    for a, b in repl:
        s = s.replace(a, b)
    # Strip \text{...} / \mathrm{...} keeping inner content
    s = re.sub(r"\\(?:text|mathrm)\{([^}]*)\}", r"\1", s)
    # Escape XML entities before inserting <sup>/<sub>
    s = escape(s)
    # Convert ^{...} and _{...}
    s = re.sub(r"\^\{([^}]+)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"_\{([^}]+)\}", r"<sub>\1</sub>", s)
    # Convert single-token ^x and _x (not inside HTML tags)
    s = re.sub(r"\^([A-Za-z0-9ℓ*+-])", r"<sup>\1</sup>", s)
    s = re.sub(r"_([A-Za-z0-9ℓθgtij])", r"<sub>\1</sub>", s)
    # Remove remaining grouping braces, then restore literal set braces
    s = s.replace("{", "").replace("}", "")
    s = s.replace("\x01LBRACE\x01", "{").replace("\x01RBRACE\x01", "}")
    # Remove any leftover raw LaTeX backslashes
    s = s.replace("\\", "")
    return s


def _inline_md_to_rl(text: str, mono_size: float = 7.2) -> str:
    """Convert Markdown inline syntax (`code`, $math$, **bold**, *italic*) safely to ReportLab XML.
    Extracts code and math spans into placeholders FIRST so bold/italic wrapping code or math works cleanly.
    """
    s = text.strip()
    tokens: dict[str, str] = {}

    def _put(val: str) -> str:
        key = f"\x00TOK{len(tokens)}\x00"
        tokens[key] = val
        return key

    # 1. Extract inline code `...`
    def _code_sub(m: re.Match) -> str:
        inner = escape(m.group(1))
        return _put(f'<font name="{FONT_MONO}" size="{mono_size:.1f}">{inner}</font>')

    s = re.sub(r"`([^`]+)`", _code_sub, s)

    # 2. Extract display $$...$$ and inline $...$ math
    def _math_sub(m: re.Match) -> str:
        return _put(_latex_math_to_rl(m.group(1)))

    s = re.sub(r"\$\$([^$]+)\$\$", _math_sub, s)
    s = re.sub(r"\$([^$]+)\$", _math_sub, s)

    # 3. Escape remaining literal XML chars
    s = escape(s)

    # 4. Bold+Italic (***), Italic (*...*, even right before closing **), then Bold (**...**)
    s = re.sub(r"\*\*\*([^*]+?)\*\*\*", r"<b><i>\1</i></b>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?=\*\*|[^*]|$)", r"<i>\1</i>", s)
    s = re.sub(r"\*\*((?:(?!\*\*).)+?)\*\*", r"<b>\1</b>", s)

    # 5. Restore tokens
    for k, v in tokens.items():
        s = s.replace(k, v)
    return s


def _plain_len(cell: str) -> int:
    s = re.sub(r"\*\*|\*|`|\$", "", cell)
    s = re.sub(r"\\[a-zA-Z]+", "X", s)
    return len(s.strip())


def _max_word_len(cell: str) -> int:
    s = re.sub(r"\*\*|\*|`|\$", "", cell)
    words = re.split(r"[\s/]+", s.strip())
    return max((len(w) for w in words), default=1)


def _make_table(rows: list[list[str]], styles, avail_w: float) -> Table:
    ncols = len(rows[0])
    # Compute heuristic column widths balancing total cell length and longest unbreakable token
    weights = []
    min_ws = []
    font_sz = 6.2 if ncols >= 10 else (6.6 if ncols >= 8 else (7.0 if ncols >= 6 else 7.5))
    mono_sz = max(font_sz - 0.5, 5.6)
    char_w = font_sz * 0.54  # approximate average char width in pt for DejaVuSans

    for c in range(ncols):
        lengths = [_plain_len(r[c]) for r in rows]
        p90_len = sorted(lengths)[min(len(lengths) - 1, max(0, int(len(lengths) * 0.85)))]
        hdr_len = lengths[0]
        # Give compact identifier/numeric columns enough width to avoid ugly 1-char wrapping
        eff_len = max(hdr_len, min(p90_len, 42))
        weights.append(max(eff_len, 5))
        # Longest token in column 0 or header determines comfortable floor
        longest_hdr_tok = _max_word_len(rows[0][c])
        floor_pt = min(longest_hdr_tok * char_w + 8.0, avail_w / max(ncols, 1) * 1.15)
        if c == 0 and ncols <= 8:
            max_c0 = max(_plain_len(r[0]) for r in rows)
            floor_pt = max(floor_pt, min(max_c0 * char_w + 8.0, 32 * mm))
        min_ws.append(max(floor_pt, 11.5 * mm))

    total_w = sum(weights)
    col_widths = [avail_w * (w / total_w) for w in weights]
    # Apply floors where possible without exceeding avail_w
    if sum(min_ws) < avail_w:
        col_widths = [max(cw, mw) for cw, mw in zip(col_widths, min_ws)]
    scale = avail_w / sum(col_widths)
    col_widths = [w * scale for w in col_widths]

    hdr_style = ParagraphStyle(
        "tbl_hdr",
        parent=styles["Normal"],
        fontName=FONT_BOLD,
        fontSize=font_sz,
        leading=font_sz + 1.8,
        textColor=colors.white,
    )
    cell_style = ParagraphStyle(
        "tbl_cell",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=font_sz,
        leading=font_sz + 1.9,
        textColor=colors.HexColor("#1a1a1a"),
    )

    data = []
    for r_idx, row in enumerate(rows):
        st = hdr_style if r_idx == 0 else cell_style
        data.append([Paragraph(_inline_md_to_rl(cell, mono_size=mono_sz), st) for cell in row])

    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3a5f")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6f9")]),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 2.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 2.8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2.8),
            ]
        )
    )
    return tbl


def build_pdf(md_path: Path = MD_PATH, pdf_path: Path = PDF_PATH) -> None:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    styles = getSampleStyleSheet()
    margin_lr = 14 * mm
    avail_w = A4[0] - 2 * margin_lr

    st_title = ParagraphStyle(
        "TitleCustom",
        parent=styles["Title"],
        fontName=FONT_BOLD,
        fontSize=13.5,
        leading=17.2,
        alignment=0,
        textColor=colors.HexColor("#0f2537"),
        spaceAfter=5,
    )
    st_meta = ParagraphStyle(
        "MetaCustom",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=7.8,
        leading=10.6,
        textColor=colors.HexColor("#334155"),
        spaceAfter=2,
    )
    st_h2 = ParagraphStyle(
        "H2Custom",
        parent=styles["Heading2"],
        fontName=FONT_BOLD,
        fontSize=10.8,
        leading=13.6,
        textColor=colors.HexColor("#1f3a5f"),
        spaceBefore=8.5,
        spaceAfter=3.5,
        keepWithNext=True,
    )
    st_h3 = ParagraphStyle(
        "H3Custom",
        parent=styles["Heading3"],
        fontName=FONT_BOLD,
        fontSize=9.2,
        leading=11.8,
        textColor=colors.HexColor("#2c5282"),
        spaceBefore=6.5,
        spaceAfter=2.5,
        keepWithNext=True,
    )
    st_h4 = ParagraphStyle(
        "H4Custom",
        parent=styles["Heading4"],
        fontName=FONT_BOLD,
        fontSize=8.5,
        leading=11.0,
        textColor=colors.HexColor("#334155"),
        spaceBefore=4.5,
        spaceAfter=2.0,
        keepWithNext=True,
    )
    st_body = ParagraphStyle(
        "BodyCustom",
        parent=styles["Normal"],
        fontName=FONT_REG,
        fontSize=8.2,
        leading=11.4,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=3.5,
    )
    st_bullet = ParagraphStyle(
        "BulletCustom",
        parent=st_body,
        leftIndent=10,
        firstLineIndent=-6.5,
        spaceAfter=2.2,
    )
    st_eq = ParagraphStyle(
        "EqCustom",
        parent=st_body,
        alignment=1,
        fontName=FONT_ITAL,
        fontSize=8.3,
        spaceBefore=2.5,
        spaceAfter=4.5,
        textColor=colors.HexColor("#0f172a"),
    )
    st_cap = ParagraphStyle(
        "CapCustom",
        parent=st_body,
        fontSize=7.4,
        leading=9.8,
        textColor=colors.HexColor("#475569"),
        alignment=1,
        spaceAfter=5,
    )

    story = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].rstrip()
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        if stripped == "---":
            story.append(Spacer(1, 2))
            story.append(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#cbd5e1")))
            story.append(Spacer(1, 3))
            i += 1
            continue
        if stripped.startswith("# "):
            story.append(Paragraph(_inline_md_to_rl(stripped[2:], mono_size=11.0), st_title))
            i += 1
            continue
        if stripped.startswith("## "):
            story.append(Paragraph(_inline_md_to_rl(stripped[3:], mono_size=9.2), st_h2))
            i += 1
            continue
        if stripped.startswith("### "):
            story.append(Paragraph(_inline_md_to_rl(stripped[4:], mono_size=8.2), st_h3))
            i += 1
            continue
        if stripped.startswith("#### "):
            story.append(Paragraph(_inline_md_to_rl(stripped[5:], mono_size=7.8), st_h4))
            i += 1
            continue
        # Keep top metadata lines (**Tim...**, **Versi...**, **Sumber...**) on separate lines
        if stripped.startswith(("**Tim ", "**Versi ", "**Sumber ")):
            story.append(Paragraph(_inline_md_to_rl(stripped, mono_size=7.0), st_meta))
            i += 1
            continue
        # Image block ![alt](rel_path)
        img_m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if img_m:
            rel_img = img_m.group(2)
            img_path = (md_path.parent / rel_img).resolve()
            if img_path.is_file():
                from PIL import Image as PILImage

                with PILImage.open(img_path) as pim:
                    iw, ih = pim.size
                target_w = min(avail_w * 0.92, 162 * mm)
                target_h = target_w * (ih / iw)
                if target_h > 92 * mm:
                    target_h = 92 * mm
                    target_w = target_h * (iw / ih)
                img_flow = Image(str(img_path), width=target_w, height=target_h)
                img_flow.hAlign = "CENTER"
                cap_flow = None
                j = i + 1
                while j < n and not lines[j].strip():
                    j += 1
                if j < n and lines[j].strip().startswith("*Gambar"):
                    cap_flow = Paragraph(_inline_md_to_rl(lines[j].strip(), mono_size=6.8), st_cap)
                    i = j + 1
                else:
                    i += 1
                block = [Spacer(1, 2), img_flow]
                if cap_flow is not None:
                    block.append(Spacer(1, 1.5))
                    block.append(cap_flow)
                story.append(KeepTogether(block))
                continue
            i += 1
            continue
        # Markdown table block
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            raw_rows = []
            while i < n and lines[i].strip().startswith("|"):
                srow = lines[i].strip()
                if not re.match(r"^\|[\s:|-]+\|$", srow):
                    cells = [c.strip() for c in srow.strip("|").split("|")]
                    raw_rows.append(cells)
                i += 1
            if raw_rows:
                story.append(Spacer(1, 2))
                story.append(_make_table(raw_rows, styles, avail_w))
                story.append(Spacer(1, 4))
            continue
        # Display equation
        if stripped.startswith("$$") and stripped.endswith("$$"):
            story.append(Paragraph(_inline_md_to_rl(stripped, mono_size=7.6), st_eq))
            i += 1
            continue
        # Bullet or numbered list item
        m_num = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if stripped.startswith("- "):
            story.append(Paragraph(f"•  {_inline_md_to_rl(stripped[2:], mono_size=7.2)}", st_bullet))
            i += 1
            continue
        if m_num:
            story.append(
                Paragraph(
                    f"{m_num.group(1)}.  {_inline_md_to_rl(m_num.group(2), mono_size=7.2)}",
                    st_bullet,
                )
            )
            i += 1
            continue
        # Regular paragraph
        para_lines = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith(("#", "|", "- ", "$$", "![", "---", "**Tim ", "**Versi ", "**Sumber "))
                or re.match(r"^\d+\.\s+", nxt)
            ):
                break
            para_lines.append(nxt)
            i += 1
        story.append(Paragraph(_inline_md_to_rl(" ".join(para_lines), mono_size=7.2), st_body))

    def _footer(canvas, doc):
        canvas.saveState()
        canvas.setFont(FONT_REG, 7.2)
        canvas.setFillColor(colors.HexColor("#64748b"))
        canvas.drawString(
            margin_lr,
            9.5 * mm,
            "RENARO Lab — Laporan Final Sprint 1 (RL-H7-01 · v1.1 · 29 Nov 2026)",
        )
        canvas.drawRightString(A4[0] - margin_lr, 9.5 * mm, f"Halaman {doc.page}")
        canvas.restoreState()

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=margin_lr,
        rightMargin=margin_lr,
        topMargin=13.5 * mm,
        bottomMargin=14.5 * mm,
        title="Laporan Final Sprint 1 (RL-H7-01) — RENARO Lab",
        author="RENARO Lab (RL, MDE, MLE, CGS)",
    )
    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    print(f"[ok] PDF built ({FONT_REG}): {pdf_path} ({pdf_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build_pdf()
