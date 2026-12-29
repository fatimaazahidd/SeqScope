"""7 · Report - choose what goes in the report, then download it (PDF) or the results table (CSV)."""
from pathlib import Path

import streamlit as st

import report_maker
import ui

ui.page_header("7 · Report", "Choose what to include, then download the report")

if ui.need_file():
    df = st.session_state.table
    name = st.session_state.filename
    motif = st.session_state.get("motif_text", "GAATTC").strip().upper() or "GAATTC"

    st.markdown(f"**FASTA file:** {name}")
    ui.kpi_cards([
        (len(df), "Sequences", "#F38B9C", "Number of sequences in the report"),
        (motif, "Motif in report", "#FFB25B", "Change it on the Motif search screen"),
    ])

    # tick boxes: every section is ticked by default, so the full report is the default
    ui.section("Choose what to include", "File name and number of sequences are always included")
    chosen = set()
    with st.container(key="card_sections"):
        if st.checkbox("Sequences, length, GC and AT content", value=True):
            chosen.add("sequences")
        if st.checkbox("Nucleotide composition (A, C, G, T counts)", value=True):
            chosen.add("composition")
        if st.checkbox(f"Motif analysis results ({motif})", value=True):
            chosen.add("motif")
        if st.checkbox("Transcribed (RNA) and translated (protein) sequences", value=True):
            chosen.add("rna_protein")
        if st.checkbox("Summary charts (composition, GC, AT and length)", value=True):
            chosen.add("charts")

    charts_png = report_maker.make_charts(df) if "charts" in chosen else {}
    pdf = report_maker.make_pdf(st.session_state.records, df, name, motif, st.session_state.user,
                                charts_png, chosen)
    stem = Path(name).stem
    st.write("")
    a, b, _ = st.columns([1, 1, 1.2])
    if a.download_button("Download report (PDF)", pdf, f"{stem}_report.pdf", "application/pdf",
                         type="primary", icon=":material/download:", width="stretch"):
        ui.mark_done(13)
    if b.download_button("Download results (CSV)", df.to_csv(index=False), f"{stem}_results.csv", "text/csv",
                         icon=":material/table:", width="stretch"):
        ui.mark_done(13)

ui.nav_buttons("screens/report.py")
