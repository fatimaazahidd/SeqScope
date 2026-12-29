"""
report_maker.py - builds the downloadable PDF report.

The charts are drawn with matplotlib (saved as PNG pictures) and the PDF is
written with fpdf2: title, file summary, tables, motif results, charts and
the transcribed / translated sequences.
"""
import io
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")                      # draw charts without opening a window
import matplotlib.pyplot as plt            # noqa: E402
from fpdf import FPDF, FontFace            # noqa: E402
from matplotlib import font_manager        # noqa: E402

import bio                                 # noqa: E402

FONT_DIR = Path(__file__).parent / "assets" / "fonts"
if not FONT_DIR.exists():                  # files flattened into one folder (e.g. GitHub upload)
    FONT_DIR = Path(__file__).parent
for ttf in FONT_DIR.glob("*.ttf"):
    font_manager.fontManager.addfont(str(ttf))
plt.rcParams["font.family"] = "Mulish"

PINK, NAVY, ORANGE, LILAC, INK, GRID = "#F38B9C", "#3D3F8F", "#FFB25B", "#8D90D4", "#2B2D5C", "#DADBEC"
BASE_COLORS = {"A": PINK, "C": NAVY, "G": ORANGE, "T": LILAC}


def short(name, width=14):
    """Long IDs go onto two lines instead of being tilted."""
    parts = name.split("|")                          # NCBI IDs -> show the accession only
    if len(parts) >= 4 and parts[3]:
        name = parts[3]
    return name if len(name) <= width else name[:width] + "\n" + name[width:width * 2]


# ---------------------------------------------------------------------------
# charts (PNG pictures)
# ---------------------------------------------------------------------------
def tidy(ax, title):
    """Same style as the app: dashed guide lines, solid axis lines, no box on top/right."""
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold", color=INK, pad=12)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#B9BBD6")
    ax.yaxis.grid(True, linestyle="--", color=GRID)
    ax.set_axisbelow(True)
    ax.tick_params(colors="#4A4C75", labelsize=9)


def to_png(fig):
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return buffer.getvalue()


def bar_chart(ids, values, color, title, unit=""):
    fig, ax = plt.subplots(figsize=(7, 3.4))
    width = 0.42 if len(ids) >= 4 else 0.25          # keep bars slim when there are few sequences
    bars = ax.bar([short(i) for i in ids], values, color=color, width=width)
    ax.bar_label(bars, labels=[f"{v:g}{unit}" for v in values], fontsize=9, color=INK, padding=3)
    ax.set_ylim(0, max(values) * 1.2 if max(values) else 1)
    tidy(ax, title)
    return to_png(fig)


def make_charts(df):
    """The four summary charts asked for in the project."""
    ids = list(df["ID"])
    pngs = {}

    # 1. nucleotide composition: one stacked horizontal bar per sequence
    fig, ax = plt.subplots(figsize=(7, 0.55 * len(ids) + 1.6))
    left = [0.0] * len(ids)
    totals = df[["A", "C", "G", "T"]].sum(axis=1).replace(0, 1)
    for base in "ACGT":
        share = list(100 * df[base] / totals)
        bars = ax.barh([short(i) for i in ids], share, left=left, color=BASE_COLORS[base], height=0.5, label=base)
        ax.bar_label(bars, labels=[f"{v:.0f}%" if v >= 7 else "" for v in share], label_type="center",
                     fontsize=8, color="white" if base in "CT" else INK)
        left = [l + s for l, s in zip(left, share)]
    ax.set_xlim(0, 100)
    ax.invert_yaxis()
    ax.legend(ncol=4, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), fontsize=9)
    tidy(ax, "Nucleotide composition (%)\n")
    ax.yaxis.grid(False)
    ax.xaxis.grid(True, linestyle="--", color=GRID)
    pngs["composition"] = to_png(fig)

    pngs["gc"] = bar_chart(ids, list(df["GC %"]), NAVY, "GC content comparison (%)", "%")
    pngs["at"] = bar_chart(ids, list(df["AT %"]), PINK, "AT content comparison (%)", "%")
    pngs["length"] = bar_chart(ids, list(df["Length"]), LILAC, "Sequence length distribution (bases)")
    return pngs


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------
class Report(FPDF):
    def header(self):
        self.set_fill_color(61, 63, 143)
        self.rect(0, 0, 210, 6, "F")                 # thin navy stripe on every page

    def footer(self):
        self.set_y(-12)
        self.set_font("Mulish", size=8)
        self.set_text_color(138, 140, 176)
        self.cell(0, 6, f"SeqScope report  ·  page {self.page_no()}", align="C")


def heading(pdf, text):
    pdf.ln(4)
    pdf.set_font("Mulish", "B", 14)
    pdf.set_text_color(61, 63, 143)
    pdf.cell(0, 9, text, new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(243, 139, 156)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.l_margin + 30, pdf.get_y())
    pdf.ln(3)
    pdf.set_font("Mulish", size=10)
    pdf.set_text_color(43, 45, 92)


def write_table(pdf, rows, widths):
    """rows[0] is the header row. Lines under the header and under every row."""
    pdf.set_font("Mulish", size=9)
    header_style = FontFace(emphasis="BOLD", color=(61, 63, 143), fill_color=(236, 236, 248))
    with pdf.table(col_widths=widths, line_height=6.5, borders_layout="HORIZONTAL_LINES",
                   headings_style=header_style, text_align="LEFT", width=sum(widths)) as table:
        for row in rows:
            cells = table.row()
            for value in row:
                cells.cell(str(value))


ALL_SECTIONS = {"sequences", "composition", "motif", "rna_protein", "charts"}


def make_pdf(records, df, filename, motif, user, chart_pngs, sections=ALL_SECTIONS):
    """sections = the parts ticked on the Report screen. Section numbers follow what is included."""
    pdf = Report()
    pdf.add_font("Mulish", "", str(FONT_DIR / "mulish-latin-400-normal.ttf"))
    pdf.add_font("Mulish", "B", str(FONT_DIR / "mulish-latin-700-normal.ttf"))
    pdf.set_auto_page_break(True, margin=16)
    pdf.add_page()

    # title
    pdf.set_font("Mulish", "B", 22)
    pdf.set_text_color(43, 45, 92)
    pdf.cell(0, 14, "SeqScope Analysis Report", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Mulish", size=10)
    pdf.set_text_color(138, 140, 176)
    pdf.cell(0, 6, f"Prepared by {user}  ·  {datetime.now():%d %B %Y, %H:%M}", new_x="LMARGIN", new_y="NEXT")

    number = 1                                      # section counter, so there are no gaps

    # file summary (always included)
    heading(pdf, f"{number}. File summary")
    write_table(pdf, [
        ["Item", "Value"],
        ["FASTA file name", filename],
        ["Number of sequences", len(df)],
        ["Total bases", f"{df['Length'].sum():,}"],
        ["Average GC content", f"{df['GC %'].mean():.2f} %"],
        ["Average AT content", f"{df['AT %'].mean():.2f} %"],
    ], (60, 120))

    # sequences: identifiers, length, GC / AT
    if "sequences" in sections:
        number += 1
        heading(pdf, f"{number}. Sequences, length, GC and AT content")
        rows = [["ID", "Description", "Length", "GC %", "AT %", "Status"]]
        for _, r in df.iterrows():
            rows.append([r["ID"], r["Description"][:38], r["Length"], r["GC %"], r["AT %"], r["Status"]])
        write_table(pdf, rows, (34, 62, 18, 18, 18, 30))

    # nucleotide composition
    if "composition" in sections:
        number += 1
        heading(pdf, f"{number}. Nucleotide composition")
        rows = [["ID", "A", "C", "G", "T", "N"]]
        for _, r in df.iterrows():
            rows.append([r["ID"], r["A"], r["C"], r["G"], r["T"], r["N"]])
        write_table(pdf, rows, (60, 24, 24, 24, 24, 24))

    # motif analysis
    if "motif" in sections:
        number += 1
        heading(pdf, f"{number}. Motif analysis  (motif: {motif})")
        rows = [["ID", "Matches", "Positions"]]
        for rec in records:
            positions = bio.find_motif(rec["sequence"], motif)
            text = ", ".join(map(str, positions[:15])) + (" ..." if len(positions) > 15 else "")
            rows.append([rec["id"], len(positions), text or "none"])
        write_table(pdf, rows, (40, 22, 118))

    # charts
    if "charts" in sections:
        number += 1
        pdf.add_page()
        heading(pdf, f"{number}. Summary charts")
        for key in ["composition", "gc", "at", "length"]:
            if pdf.get_y() > 190:
                pdf.add_page()
            pdf.image(io.BytesIO(chart_pngs[key]), w=170)
            pdf.ln(4)

    # transcribed and translated sequences
    if "rna_protein" not in sections:
        return bytes(pdf.output())
    number += 1
    pdf.add_page()
    heading(pdf, f"{number}. Transcribed and translated sequences")
    for rec in records:
        seq = rec["sequence"]
        pdf.set_font("Mulish", "B", 11)
        pdf.cell(0, 7, f">{rec['id']}  {rec['description']}", new_x="LMARGIN", new_y="NEXT")
        for label, text in [("RNA", bio.transcribe(seq)), ("Protein", bio.translate(seq))]:
            pdf.set_font("Mulish", "B", 9)
            pdf.cell(0, 5, f"{label} ({len(text)} letters):", new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Courier", size=8)
            shown = text[:1200] + (" ..." if len(text) > 1200 else "")
            pdf.multi_cell(0, 4, shown)
            pdf.ln(1)
        pdf.ln(3)
    return bytes(pdf.output())
