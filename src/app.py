import streamlit as st
from protein_queries import get_protein, get_protein_ids, get_proteins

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
    for protein in results:
        protein["pdb_id"] = f"https://www.rcsb.org/structure/{protein['pdb_id']}"

    st.write(f"{len(results)} protein entities")
    st.dataframe(results, hide_index=True, column_config={
        "pdb_id": st.column_config.LinkColumn("PDB ID", display_text=r"https://www\.rcsb\.org/structure/(.*)")
    })


with compare:
    protein_ids = get_protein_ids()

    if protein_ids:
        selected = []
        for number, column in enumerate(st.columns(2), start=1):
            with column:
                protein_id = st.selectbox(f"Protein {number}", protein_ids)
                protein = get_protein(protein_id)
                selected.append(protein)

                st.subheader(protein["protein_name"])
                st.markdown(f"PDB ID: [{protein['pdb_id']}](https://www.rcsb.org/structure/{protein['pdb_id']})")
                st.write("Entity ID:", protein["entity_id"])
                st.write("Organism:", ", ".join(protein["source_organism"]))
                st.write("Experimental method:", protein["experimental_method"])
                st.write("Sequence length:", protein["sequence_length"])

                st.code(protein["sequence"], language=None, wrap_lines=True)

        first, second = selected
        difference = abs(second["sequence_length"] - first["sequence_length"])
        st.write(f"Length difference: {difference}")

        aminoacids = []
        for amino_acid in sorted(set(first["sequence"] + second["sequence"])):
            aminoacids.append({
                "Amino acid": amino_acid,
                "Protein 1": 100 * first["sequence"].count(amino_acid) / len(first["sequence"]),
                "Protein 2": 100 * second["sequence"].count(amino_acid) / len(second["sequence"]),
            })

        st.subheader("Amino acid composition")
        st.bar_chart(aminoacids, x="Amino acid", y=["Protein 1", "Protein 2"], y_label="Percentage (%)", stack=False)
   
    else:
        st.write("No proteins available to compare.")


with st.bottom:
    st.write('Final project for Advanced Database Design, Kent State University. Fall 2026')
