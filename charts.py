"""
charts.py - colours and the interactive bar charts (made with Plotly).

Every bar carries a short sentence in `customdata`; the app shows that
sentence when the user hovers or clicks the bar.
"""
import plotly.graph_objects as go

# ---- colour palette ---------------------------------------------------------
PINK, NAVY, ORANGE, LILAC = "#F38B9C", "#3D3F8F", "#FFB25B", "#8D90D4"


def colors(dark=False):
    """Colours for light or dark mode (navy is lightened in dark mode so it stays visible)."""
    navy = "#6A6FE0" if dark else NAVY
    lilac = "#C3C5F2" if dark else LILAC                  # paler in dark mode so C and T look different
    return {
        "A": PINK, "C": navy, "G": ORANGE, "T": lilac,       # one colour per base
        "GC": navy, "AT": PINK, "length": lilac, "motif": ORANGE,
        "text": "#E6E7FA" if dark else "#26283F",
        "muted": "#B4B6DE" if dark else "#5C5F80",
        "grid": "#3A3D72" if dark else "#DADBEC",
        "axis": "#575A93" if dark else "#B9BBD6",
        "hover_bg": "#2A2D57" if dark else "#FFFFFF",
    }


def short_id(name):
    """NCBI IDs like 'gi|4104054|gb|AH007193.1|SEG_CVIGS' -> just the accession 'AH007193.1'."""
    parts = name.split("|")
    return parts[3] if len(parts) >= 4 and parts[3] else name


def wrap(name, width=14):
    """Break long IDs like 'seq1_Homo_sapiens_sample' onto two or three lines instead of tilting them."""
    parts = short_id(name).split("_")
    lines, line = [], ""
    for part in parts:
        piece = part if line == "" else "_" + part
        if line and len(line) + len(piece) > width:
            lines.append(line)
            line = part
        else:
            line += piece
    lines.append(line)
    return "<br>".join(lines[:3])                    # at most 3 lines under a bar


def style(fig, c, height=320, n_bars=None):
    """Shared look: dashed guide lines, solid axis lines, slim bars, no tilted labels."""
    fig.update_layout(
        height=height, margin=dict(l=70, r=20, t=40, b=70),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Mulish, sans-serif", size=14, color=c["text"]),
        hoverlabel=dict(bgcolor=c["hover_bg"], font=dict(family="Mulish", size=14, color=c["text"])),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=None),
        bargap=0.45, clickmode="event+select", dragmode=False,
        uniformtext=dict(minsize=12, mode="show"),       # value labels never shrink
    )
    fig.update_xaxes(showgrid=False, showline=True, linecolor=c["axis"], linewidth=1.5, tickangle=0,
                     ticks="outside", tickcolor=c["axis"], fixedrange=True, automargin=True,
                     tickfont=dict(color=c["text"]), title_font=dict(color=c["muted"]))
    fig.update_yaxes(showgrid=True, gridcolor=c["grid"], griddash="dash", showline=True,
                     linecolor=c["axis"], linewidth=1.5, zeroline=False, fixedrange=True, automargin=True,
                     tickfont=dict(color=c["muted"]), title_font=dict(color=c["muted"]))
    fig.update_layout(legend_font=dict(color=c["text"]))
    if n_bars is not None and n_bars < 5:            # few sequences -> add empty space so bars stay slim
        pad = (5 - n_bars) / 2
        fig.update_xaxes(range=[-0.5 - pad, n_bars - 0.5 + pad])
    return fig


def value_bars(ids, values, color, label, unit, c, explain):
    """One slim bar per sequence (used for GC %, AT % and length)."""
    fig = go.Figure(go.Bar(
        x=[wrap(i) for i in ids], y=values, marker_color=color, marker_cornerradius=8, width=0.42,
        text=[f"{v:g}{unit}" for v in values], textposition="outside", cliponaxis=False,
        customdata=[explain(i, v) for i, v in zip(ids, values)],
        hovertemplate="%{customdata}<extra></extra>", name=label,
    ))
    style(fig, c, n_bars=len(ids))
    fig.update_layout(showlegend=False)
    fig.update_yaxes(title_text=label, range=[0, max(values + [1]) * 1.2])
    return fig


def gc_chart(df, c):
    return value_bars(list(df["ID"]), list(df["GC %"]), c["GC"], "GC content (%)", "%", c,
                      lambda i, v: f"{i}: {v}% of its bases are G or C")


def at_chart(df, c):
    return value_bars(list(df["ID"]), list(df["AT %"]), c["AT"], "AT content (%)", "%", c,
                      lambda i, v: f"{i}: {v}% of its bases are A or T")


def length_chart(df, c):
    return value_bars(list(df["ID"]), list(df["Length"]), c["length"], "Length (bases)", "", c,
                      lambda i, v: f"{i} is {v} bases long")


def composition_chart(df, c):
    """Nucleotide composition: one slim horizontal bar per sequence, split into A / C / G / T parts."""
    fig = go.Figure()
    ids = [wrap(i, 20) for i in df["ID"]]
    for base in "ACGT":
        total = df[["A", "C", "G", "T"]].sum(axis=1).replace(0, 1)
        pct = (100 * df[base] / total).round(1)
        fig.add_bar(
            y=ids, x=pct, name=base, orientation="h", marker_color=c[base], width=0.5,
            text=[f"{p:g}%" if p >= 7 else "" for p in pct], textposition="inside", insidetextanchor="middle",
            textfont=dict(color="#FFFFFF" if base == "C" else "#2B2D5C", size=13),
            customdata=[f"{i}: {n} {base} bases ({p:g}% of the sequence)" for i, n, p in zip(df["ID"], df[base], pct)],
            hovertemplate="%{customdata}<extra></extra>",
        )
    fig.update_layout(barmode="stack", legend_traceorder="normal")
    style(fig, c, height=max(240, 80 * len(df) + 110))
    fig.update_xaxes(range=[0, 100], ticksuffix="%", showgrid=True, gridcolor=c["grid"], griddash="dash")
    fig.update_yaxes(showgrid=False, autorange="reversed")
    return fig


def base_total_chart(totals, c):
    """Total A, C, G, T in the whole file (Home screen)."""
    bases = list("ACGT")
    fig = go.Figure(go.Bar(
        x=bases, y=[totals[b] for b in bases], marker_color=[c[b] for b in bases], marker_cornerradius=8, width=0.42,
        text=[f"{totals[b]:,}" for b in bases], textposition="outside", cliponaxis=False,
        customdata=[f"The file has {totals[b]:,} {b} bases in total" for b in bases],
        hovertemplate="%{customdata}<extra></extra>",
    ))
    style(fig, c, height=300)
    fig.update_layout(showlegend=False)
    fig.update_yaxes(range=[0, max(totals.values()) * 1.2])
    return fig


def codon_chart(counts, c):
    names = ["ATG", "TAA", "TAG", "TGA"]
    fig = go.Figure(go.Bar(
        x=["ATG<br>start", "TAA<br>stop", "TAG<br>stop", "TGA<br>stop"], y=[counts[n] for n in names],
        marker_color=[c["AT"], c["GC"], c["GC"], c["GC"]], marker_cornerradius=8, width=0.42,
        text=[counts[n] for n in names], textposition="outside", cliponaxis=False,
        customdata=[f"{n} appears {counts[n]} times" for n in names],
        hovertemplate="%{customdata}<extra></extra>",
    ))
    style(fig, c, height=300)
    fig.update_layout(showlegend=False)
    fig.update_yaxes(range=[0, max(list(counts.values()) + [1]) * 1.25])
    return fig


def motif_chart(ids, hits, motif, c):
    return value_bars(ids, hits, c["motif"], "Matches", "", c,
                      lambda i, v: f"'{motif}' was found {v} times in {i}")


def compare_chart(df, c):
    """GC % and AT % side by side for the chosen sequences (pink / navy pairs)."""
    fig = go.Figure()
    for col, color in [("GC %", c["GC"]), ("AT %", c["AT"])]:
        fig.add_bar(
            x=[wrap(i) for i in df["ID"]], y=df[col], name=col, marker_color=color, marker_cornerradius=6,
            text=[f"{v:g}%" for v in df[col]], textposition="outside", cliponaxis=False,
            customdata=[f"{i}: {col.split()[0]} content is {v}%" for i, v in zip(df["ID"], df[col])],
            hovertemplate="%{customdata}<extra></extra>",
        )
    fig.update_layout(barmode="group", bargroupgap=0.15)
    style(fig, c, n_bars=len(df))
    fig.update_yaxes(range=[0, 110], ticksuffix="%")
    return fig
