"""2 · Composition - length, base counts, GC / AT content and the four charts."""
import streamlit as st

import charts
import ui

ui.page_header("2 · Composition", "Length, nucleotide composition, GC and AT content")

if ui.need_file():
    ui.mark_done(4, 5, 12)
    df = st.session_state.table
    c = ui.chart_colors()
    ui.section("Composition table", "Number of each base, and GC / AT as a percent of A + C + G + T")
    ui.table(df[["ID", "Length", "A", "C", "G", "T", "N", "GC %", "AT %"]],
             right=("Length", "A", "C", "G", "T", "N", "GC %", "AT %"))
    st.write("")
    ui.chart(charts.composition_chart(df, c), "comp", "Nucleotide composition",
             "Each bar is one sequence split into its A, C, G and T share. Click a coloured part to see the count.")
    ui.chart(charts.gc_chart(df, c), "gc", "GC content comparison",
             "Percent of G + C bases in each sequence. GC-rich DNA is more stable.")
    ui.chart(charts.at_chart(df, c), "at", "AT content comparison",
             "Percent of A + T bases in each sequence. GC % + AT % = 100 %.")
    ui.chart(charts.length_chart(df, c), "length", "Sequence length distribution",
             "Number of bases in each sequence, so you can compare their sizes.")

ui.nav_buttons("screens/composition.py")
