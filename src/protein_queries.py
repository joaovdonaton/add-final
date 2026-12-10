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


def get_organism_statistics():
    return list(proteins.aggregate([
        {"$unwind": "$source_organism"},
        {"$group": {
            "_id": "$source_organism",
            "protein_count": {"$sum": 1},
            "pdb_ids": {"$addToSet": "$pdb_id"},
            "avg_length": {"$avg": "$sequence_length"},
            "min_length": {"$min": "$sequence_length"},
            "max_length": {"$max": "$sequence_length"},
        }},
        {"$project": {
            "_id": 0,
            "organism": "$_id",
            "protein_count": 1,
            "pdb_entries": {"$size": "$pdb_ids"},
            "avg_length": {"$round": ["$avg_length", 1]},
            "min_length": 1,
            "max_length": 1,
        }},
        {"$sort": {"protein_count": -1, "organism": 1}},
    ]))


def get_length_rankings():
    return list(proteins.aggregate([
        {"$unwind": "$source_organism"},
        {"$setWindowFields": {
            "partitionBy": "$source_organism",
            "sortBy": {"sequence_length": -1},
            "output": {
                "length_rank": {"$rank": {}},
                "organism_avg_length": {
                    "$avg": "$sequence_length",
                    "window": {"documents": ["unbounded", "unbounded"]},
                },
            },
        }},
        {"$project": {
            "_id": 0,
            "organism": "$source_organism",
            "pdb_id": 1,
            "entity_id": 1,
            "protein_name": 1,
            "sequence_length": 1,
            "length_rank": 1,
            "organism_avg_length": {"$round": ["$organism_avg_length", 1]},
        }},
        {"$sort": {"organism": 1, "length_rank": 1, "pdb_id": 1, "entity_id": 1}},
    ]))


def get_length_distribution(min_length, max_length, bucket_count):
    span = max_length - min_length + 1
    boundaries = []
    for i in range(bucket_count + 1):
        boundaries.append(min_length + i * span // bucket_count)

    buckets = proteins.aggregate([
        {"$match": {"sequence_length": {"$gte": min_length, "$lte": max_length}}},
        {"$bucket": {
            "groupBy": "$sequence_length",
            "boundaries": boundaries,
            "output": {"protein_count": {"$sum": 1}},
        }},
    ])

    counts = {}
    for bucket in buckets:
        counts[bucket["_id"]] = bucket["protein_count"]

    distribution = []
    for i in range(bucket_count):
        lower = boundaries[i]
        upper = boundaries[i + 1] - 1
        distribution.append({
            "length_range": f"{lower}–{upper}",
            "protein_count": counts.get(lower, 0),
        })

    return distribution
