"""Minimal Streamlit interface for MutCheck."""

import streamlit as st


st.set_page_config(page_title="MutCheck", page_icon="🧬", layout="centered")
st.title("MutCheck")
st.write("Enter a reference and an experimental coding DNA sequence.")

reference_sequence = st.text_area("Reference DNA sequence", height=120)
experimental_sequence = st.text_area("Experimental DNA sequence", height=120)

st.caption("Mutation analysis will be available in Checkpoint 3.")
