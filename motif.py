"""5 · Motif search - find a short DNA pattern in every sequence."""
import pandas as pd
import streamlit as st

import bio
import charts
import ui

ui.page_header("5 · Motif search", "Find a short DNA pattern (motif) in every sequence")

if ui.need_file():
    records = st.session_state.records
    motif = st.text_input("Motif to search for (letters A, C, G, T only)", key="motif_text").strip().upper()
    if not motif or any(ch not in bio.VALID_BASES for ch in motif):
        st.warning("Please type a motif using only A, C, G and T, for example GAATTC.")
    else:
        ui.mark_done(10)
        hits = {r["id"]: bio.find_motif(r["sequence"], motif) for r in records}
        total = sum(len(p) for p in hits.values())
        ui.kpi_cards([
            (total, f"Matches of {motif}", "#FFB25B", "All matches in all sequences"),
            (sum(1 for p in hits.values() if p), "Sequences with a match", "#3D3F8F", "Sequences where the motif appears"),
            (len(motif), "Motif length (bases)", "#8D90D4", "Number of letters searched"),
        ])
        ids = list(hits)
        ui.chart(charts.motif_chart(ids, [len(hits[i]) for i in ids], motif, ui.chart_colors()), "motif",
                 "Matches per sequence", f"How many times '{motif}' appears in each sequence.")
        ui.section("Match positions")
        rows = [{"ID": i, "Matches": len(p), "Positions": ", ".join(map(str, p)) or "none"} for i, p in hits.items()]
        ui.table(pd.DataFrame(rows), right=("Matches",))

        st.write("")
        ui.section("See the matches", "Orange letters are the motif")
        chosen = st.selectbox("Sequence", [i for i in ids if hits[i]] or ids)
        seq = next(r["sequence"] for r in records if r["id"] == chosen)
        ui.seq_box(seq, {p - 1 + k: "hit" for p in hits[chosen] for k in range(len(motif))})

ui.nav_buttons("screens/motif.py")
