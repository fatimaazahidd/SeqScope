"""Home - upload a FASTA file and see a quick overview of it."""
from pathlib import Path

import streamlit as st

import charts
import ui

ui.page_header("Home", "Upload a FASTA file to start the analysis")

with st.container(key="card_upload"):
    ui.section("Upload FASTA file", "A FASTA file can hold many DNA sequences. Each one starts with a line beginning with '>'.")
    file = st.file_uploader("FASTA file", type=["fasta", "fa", "fna", "txt"], label_visibility="collapsed")
    if file is not None and file.name != st.session_state.get("filename"):
        ui.load_file(file.name, file.getvalue().decode("utf-8", errors="replace"))
    if st.button("Use the sample file", icon=":material/science:"):
        sample = Path(__file__).parent.parent / "data" / "sample_sequences.fasta"
        ui.load_file(sample.name, sample.read_text())

if st.session_state.get("records"):
    df = st.session_state.table
    ui.kpi_cards([
        (len(df), "Sequences in file", "#F38B9C", "How many '>' records the file contains"),
        (f"{df['Length'].sum():,}", "Total bases", "#3D3F8F", "All sequence lengths added together"),
        (f"{df['GC %'].mean():.1f}%", "Average GC content", "#FFB25B", "Mean of the GC % of every sequence"),
        (f"{(df['Status'] == 'Valid').sum()} / {len(df)}", "Valid sequences", "#8D90D4", "Sequences with only A, C, G, T"),
    ])
    left, right = st.columns([1.5, 1], gap="large")
    with left:
        ui.section(f"Sequences in {st.session_state.filename}")
        ui.table(df[["ID", "Description", "Length"]], right=("Length",))
    with right:
        totals = {b: int(df[b].sum()) for b in "ACGT"}
        ui.chart(charts.base_total_chart(totals, ui.chart_colors()), "home_bases", "Bases in the file",
                 "How many A, C, G and T bases the whole file contains. Click a bar to see its exact count.")

ui.nav_buttons("screens/home.py")
