"""3 · Transform - complement, reverse complement, RNA and protein."""
import streamlit as st

import bio
import ui

ui.page_header("3 · Transform", "Complement, reverse complement, transcription and translation")

if ui.need_file():
    ui.mark_done(6, 7, 8)
    records = st.session_state.records
    chosen = st.selectbox("Sequence", [r["id"] for r in records])
    seq = next(r["sequence"] for r in records if r["id"] == chosen)

    st.caption("Tip: use the copy button in the top-right corner of each box.")
    ui.section("Original DNA", f"{len(seq)} bases")
    ui.copy_box(seq)
    ui.section("Complement", "A ↔ T and G ↔ C")
    ui.copy_box(bio.complement(seq))
    ui.section("Reverse complement", "The complement read backwards")
    ui.copy_box(bio.reverse_complement(seq))
    ui.section("RNA (transcription)", "Every T becomes U")
    ui.copy_box(bio.transcribe(seq))
    ui.section("Protein (translation)", "Every 3 bases (codon) become one amino acid · M = start · * = stop")
    ui.copy_box(bio.translate(seq))

ui.nav_buttons("screens/transform.py")
