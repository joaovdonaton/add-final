import argparse
import os
from tqdm import tqdm

from Bio.PDB.MMCIF2Dict import MMCIF2Dict
from pymongo import MongoClient

parser = argparse.ArgumentParser()
parser.add_argument("directory")
args = parser.parse_args()

client = MongoClient("mongodb://localhost:27017/")
proteins = client["protein_db"]["proteins"]

source_fields = [
    ("_entity_src_gen.entity_id",
     "_entity_src_gen.pdbx_gene_src_scientific_name"),
    ("_entity_src_nat.entity_id",
     "_entity_src_nat.pdbx_organism_scientific"),
    ("_pdbx_entity_src_syn.entity_id",
     "_pdbx_entity_src_syn.organism_scientific"),
]

for filename in tqdm(sorted(os.listdir(args.directory))):
    if not filename.endswith(".cif"):
        continue

    path = os.path.join(args.directory, filename)
    data = MMCIF2Dict(path)

    pdb_id = data["_entry.id"][0]
    experimental_method = ", ".join(data["_exptl.method"])

    protein_names = dict(zip(
        data["_entity.id"],
        data["_entity.pdbx_description"],
    ))

    organisms = {}
    for id_field, organism_field in source_fields:
        for entity_id, organism in zip(
            data.get(id_field, []),
            data.get(organism_field, []),
        ):
            if organism not in ("?", "."):
                organisms.setdefault(entity_id, [])
                if organism not in organisms[entity_id]:
                    organisms[entity_id].append(organism)

    for entity_id, polymer_type, sequence in zip(
        data["_entity_poly.entity_id"],
        data["_entity_poly.type"],
        data["_entity_poly.pdbx_seq_one_letter_code_can"],
    ):
        if polymer_type.startswith("polypeptide"):
            sequence = "".join(sequence.split())

            protein = {
                "_id": f"{pdb_id}_{entity_id}",
                "pdb_id": pdb_id,
                "entity_id": entity_id,
                "protein_name": protein_names[entity_id],
                "sequence": sequence,
                "sequence_length": len(sequence),
                "source_organism": organisms.get(entity_id, []),
                "experimental_method": experimental_method,
            }

            proteins.replace_one(
                {"_id": protein["_id"]},
                protein,
                upsert=True,
            )
