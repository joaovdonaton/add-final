from pymongo import MongoClient


client = MongoClient("mongodb://localhost:27017/")
proteins = client["protein_db"]["proteins"]

queries = [
    ("pdb_id", {"pdb_id": "4HHB"}),
    ("sequence_length", {"sequence_length": {"$gte": 100, "$lte": 150}}),
]

for field, query in queries:
    index = proteins.create_index(field)
    print("\nQuery:", query)

    for method, hint in [("Collection scan", {"$natural": 1}), ("Index scan", index)]:
        report = proteins.database.command(
            "explain",
            {"find": proteins.name, "filter": query, "hint": hint},
            verbosity="executionStats",
        )
        stats = report["executionStats"]
        print(method)
        print("Documents examined:", stats["totalDocsExamined"])
        print("Keys examined:", stats["totalKeysExamined"])
        print("Returned:", stats["nReturned"])
        print("Time (ms):", stats["executionTimeMillis"])

client.close()
