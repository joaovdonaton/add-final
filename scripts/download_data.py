import gzip
import os

import requests
from tqdm import tqdm


os.makedirs("data/archives", exist_ok=True)

with open("pdb_ids.txt") as file:
    pdb_ids = file.read().split()

for pdb_id in tqdm(pdb_ids):
    path = f"data/{pdb_id.lower()}.cif"
    if os.path.exists(path):
        continue

    response = requests.get(f"https://files.rcsb.org/download/{pdb_id}.cif.gz", timeout=60)
    response.raise_for_status()
    content = gzip.decompress(response.content)

    with open(f"data/archives/{pdb_id.lower()}.cif.gz", "wb") as file:
        file.write(response.content)

    with open(path, "wb") as file:
        file.write(content)
