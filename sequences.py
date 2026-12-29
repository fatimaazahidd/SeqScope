"""1 · Sequences - IDs, descriptions and validation of every sequence."""
import streamlit as st

import bio
import ui

ui.page_header("1 · Sequences", "Identifiers, descriptions and validation")

if ui.need_file():
    ui.mark_done(2, 3)
    df = st.session_state.table
    ui.kpi_cards([
        ((df["Status"] == "Valid").sum(), "Valid", "#8D90D4", "Only A, C, G, T"),
        ((df["Status"] == "Ambiguous").sum(), "Ambiguous", "#FFB25B", "Also contain N (unknown base)"),
        ((df["Status"] == "Invalid").sum(), "Invalid", "#F38B9C", "Contain letters that are not DNA"),
    ])
    ui.section("All sequences", "Valid = only A, C, G, T · Ambiguous = also N · Invalid = other letters")
    ui.table(df[["ID", "Description", "Length", "Status", "Note"]], right=("Length",))

    st.write("")
    ui.section("View a sequence", "Pink letters are invalid, orange letters are N")
    records = st.session_state.records
    chosen = st.selectbox("Sequence", [r["id"] for r in records])
    seq = next(r["sequence"] for r in records if r["id"] == chosen)
    colour = {i: ("amb" if ch == "N" else "bad") for i, ch in enumerate(seq) if ch not in bio.VALID_BASES}
    ui.seq_box(seq, colour)

ui.nav_buttons("screens/sequences.py")
