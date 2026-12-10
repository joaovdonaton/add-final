import streamlit as st
from pymongo import MongoClient


client = MongoClient("mongodb://localhost:27017/")

proteins = client["protein_db"]["proteins"]

st.title("ProQueries")

st.image("images/hemoglobin.png", caption='3D visualization of Hemoglobin structure, in cartoon visualization. This visualization is from Protein Data Bank', width=400)

st.write('Welcome to ProQueries!')

pdb_id = st.text_input("PDB ID").strip().upper()

query = {}
if pdb_id:
    query["pdb_id"] = pdb_id

results = list(proteins.find(query, {"_id": 0}))

st.write(f"{len(results)} protein entities")
st.dataframe(results, hide_index=True)


with st.bottom:
    st.write('Final project for Advanced Database Design, Kent State University. Fall 2026')