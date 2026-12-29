"""6 · Compare - compare two or more sequences."""
import pandas as pd
import streamlit as st

import bio
import charts
import ui

ui.page_header("6 · Compare", "Compare two or more sequences side by side")

if ui.need_file():
    df = st.session_state.table
    records = st.session_state.records
    ids = list(df["ID"])
    chosen = st.multiselect("Choose 2 or more sequences", ids, default=ids[:3])
    if len(chosen) < 2:
        st.warning("Please choose at least two sequences.")
    else:
        ui.mark_done(11)
        part = df[df["ID"].isin(chosen)]
        ui.section("Side by side")
        ui.table(part[["ID", "Length", "A", "C", "G", "T", "GC %", "AT %", "Status"]],
                 right=("Length", "A", "C", "G", "T", "GC %", "AT %"))
        st.write("")
        ui.chart(charts.compare_chart(part, ui.chart_colors()), "compare", "GC and AT content",
                 "GC % (navy) and AT % (pink) of each chosen sequence next to each other.")

        ui.section("Similarity (%)", "Percent of positions with the same base, over the shorter sequence")
        seqs = {r["id"]: r["sequence"] for r in records}
        rows = []
        for a in chosen:
            row = {"ID": a}
            for b in chosen:
                row[b] = "-" if a == b else f"{bio.similarity(seqs[a], seqs[b])}%"
            rows.append(row)
        ui.table(pd.DataFrame(rows), right=tuple(chosen))

ui.nav_buttons("screens/compare.py")
