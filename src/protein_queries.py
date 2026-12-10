import re

from pymongo import MongoClient


client = MongoClient("mongodb://localhost:27017/")
proteins = client["protein_db"]["proteins"]


def get_proteins(pdb_id, sequence_regex, protein_name, min_length, max_length, human_only):
    query = {"sequence_length": {"$gte": min_length}}
    
    if pdb_id:
        query["pdb_id"] = pdb_id
    if sequence_regex:
        query["sequence"] = {"$regex": sequence_regex, "$options": "i"}
    if protein_name:
        query["protein_name"] = {"$regex": re.escape(protein_name), "$options": "i"}
    if max_length is not None:
        query["sequence_length"]["$lte"] = max_length
    if human_only:
        query["source_organism"] = "Homo sapiens"

    return list(proteins.find(query, {"_id": 0}))


def get_protein_ids():
    return sorted(proteins.distinct("_id"))


def get_protein(protein_id):
    return proteins.find_one({"_id": protein_id})
