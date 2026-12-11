# add-final
Advanced Database Design Final Project Fall 2026

## ProQueries

A streamlit application that allows querying information from [PDB](https://www.rcsb.org/) (Protein Data Bank) data.

## Setup to run

**Note:** the setup and testing was done on a MacOS computer, with a Conda environment on Python 3.11

##### Install requirements
Install dependencies
```
pip install -r requirements.txt
```

Install MongoDB (this is for mac homebrew but should simple for windows/linux too)
```
brew tap mongodb/brew
brew install mongodb-community@8.0
brew services start mongodb-community@8.0
```

##### Data setup

Create `data/` directory for the .CIF files.

For the database setup, you can either run `scripts/download_data.py` to download the full dataset CFI files, andd then `scripts/parse_data.py` to insert them into the MongoDB database.

**ALTERNATIVELY:** you can just import the data from the `protein_db.archive.gz` using MongoDB, by running `mongorestore --archive=protein_db.archive.gz --gzip`

#### Running it

I have a script for running the streamlit app:

```./scripts/run_app.sh```