import streamlit as st
from protein_queries import get_proteins

st.set_page_config(layout="wide")

st.title("ProQueries")
st.image("images/hemoglobin.png", caption='3D visualization of Hemoglobin structure, in cartoon visualization. This visualization is from Protein Data Bank', width=600)
st.write('Welcome to ProQueries!')

explore, compare, dataset = st.tabs(["Explore", "Compare", "Dataset"])


with explore:
    st.caption('Note: leave empty to not filter by this field')
    pdb_id = st.text_input("PDB ID").strip().upper()
    sequence_regex = st.text_input("Amino acid regex").strip()
    protein_name = st.text_input("Protein name").strip()
    min_length = st.number_input("Minimum sequence length", min_value=0, step=1)
    max_length = st.number_input("Maximum sequence length", min_value=min_length, value=None, step=1, placeholder="No maximum")
    human_only = st.checkbox("In humans")

    results = get_proteins(pdb_id, sequence_regex, protein_name, min_length, max_length, human_only)

    st.write(f"{len(results)} protein entities")
    st.dataframe(results, hide_index=True)


with st.bottom:
    st.write('Final project for Advanced Database Design, Kent State University. Fall 2026')
