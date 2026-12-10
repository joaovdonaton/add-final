import streamlit as st
from protein_queries import get_length_distribution, get_length_rankings, get_organism_statistics, get_protein, get_protein_ids, get_proteins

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


with dataset:
    st.subheader("Organism statistics")
    st.caption('This aggregates protein sequence statistics (mostly around sequence lengths) by organism. The table just shows the computed stats, and the histogram below is # of proteins per organism in the PDB subset imported.')

    statistics = get_organism_statistics()
    st.dataframe(statistics, hide_index=True, column_order=[
        "organism", "protein_count", "pdb_entries", "avg_length", "min_length", "max_length",
    ], column_config={
        "organism": "Organism",
        "protein_count": "Protein entities",
        "pdb_entries": "Distinct PDB entries",
        "avg_length": "Average length",
        "min_length": "Minimum length",
        "max_length": "Maximum length",
    })

    chart_statistics = []
    for organism in statistics:
        if organism["protein_count"] > 1:
            chart_statistics.append(organism)

    st.caption("Protein entities per organism. Only organisms with at least two protein entities are shown.")
    if chart_statistics:
        st.bar_chart(chart_statistics, x="organism", y="protein_count", x_label="Organism", y_label="Protein entities", horizontal=True, sort=False)

    st.subheader("Protein length rankings by organism")
    st.caption("Rank 1 is the longest protein entity within each organism in this dataset. Equal lengths share a rank, with gaps after ties. Proteins with multiple sources appear under each organism; unknown sources are excluded.")

    rankings = get_length_rankings()
    for protein in rankings:
        protein["pdb_id"] = f"https://www.rcsb.org/structure/{protein['pdb_id']}"

    st.dataframe(rankings, hide_index=True, column_order=[
        "organism", "length_rank", "pdb_id", "sequence_length", "organism_avg_length",
    ], column_config={
        "organism": "Organism",
        "length_rank": "Length rank",
        "pdb_id": st.column_config.LinkColumn("PDB ID", display_text=r"https://www\.rcsb\.org/structure/(.*)"),
        "sequence_length": "Length (amino acids)",
        "organism_avg_length": "Organism average length",
    })

    st.subheader("Sequence length distribution")
    st.caption("Lengths are in amino acids. Both limits are included; proteins outside the range are excluded.")

    distribution_min = st.number_input("Minimum length", min_value=0, value=0, step=1)
    distribution_max = st.number_input("Maximum length", min_value=distribution_min, value=max(1000, distribution_min), step=1)
    span = distribution_max - distribution_min + 1
    bucket_count = st.number_input("Number of buckets", min_value=1, max_value=span, value=min(5, span), step=1)

    distribution = get_length_distribution(distribution_min, distribution_max, bucket_count)
    # st.dataframe(distribution, hide_index=True, column_order=["length_range", "protein_count"], column_config={
    #     "length_range": "Sequence length",
    #     "protein_count": "Protein entities",
    # })

    if distribution:
        st.bar_chart(distribution, x="length_range", y="protein_count", x_label="Sequence length (amino acids)", y_label="Protein entities", sort=False)


with st.bottom:
    st.write('Final project for Advanced Database Design, Kent State University. Fall 2026')
