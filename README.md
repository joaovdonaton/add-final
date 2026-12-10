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


##### Setup database
- Download .cif files for proteins and store them in `/data`
- Run `src\scripts\parse_data.py` to parse and extract data from `/data` and automatically insert into the local MongoDB installation
