"""4 · Codons - where the start (ATG) and stop (TAA, TAG, TGA) codons are."""
import pandas as pd
import streamlit as st

import bio
import charts
import ui

ui.page_header("4 · Codons", "Start codon ATG and stop codons TAA, TAG, TGA")

if ui.need_file():
    ui.mark_done(9)
    records = st.session_state.records
    chosen = st.selectbox("Sequence", [r["id"] for r in records])
    seq = next(r["sequence"] for r in records if r["id"] == chosen)
    found = bio.find_codons(seq)
    counts = {name: sum(1 for f in found if f["Codon"] == name) for name in ["ATG", "TAA", "TAG", "TGA"]}

    ui.kpi_cards([
        (counts["ATG"], "ATG · start", "#F38B9C", "Start codon: where a protein can begin"),
        (counts["TAA"], "TAA · stop", "#3D3F8F", "Stop codon"),
        (counts["TAG"], "TAG · stop", "#FFB25B", "Stop codon"),
        (counts["TGA"], "TGA · stop", "#8D90D4", "Stop codon"),
    ])
    left, right = st.columns([1, 1], gap="large")
    with left:
        ui.chart(charts.codon_chart(counts, ui.chart_colors()), "codons", "Codon counts",
                 "How many times each start and stop codon appears in the chosen sequence.")
    with right:
        ui.section("Codon positions", "Position = number of the first base of the codon")
        if len(found) > 200:                          # very long sequences: show the first 200 only
            st.caption(f"Showing the first 200 of {len(found):,} codons.")
        with st.container(height=380, border=False):
            ui.table(pd.DataFrame(found[:200], columns=["Codon", "Type", "Position"]), right=("Position",))

ui.nav_buttons("screens/codons.py")
