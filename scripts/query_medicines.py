"""
Step 3c - Query the medicines data (together with the IDMP ontology) with SPARQL.

Run from the project folder (after csv_to_rdf.py):

    python scripts/query_medicines.py        # run all queries in queries/medicines/
    python scripts/query_medicines.py 02     # run only the query whose file name starts with "02"

We load TWO files into one graph:
  * output/medicines.ttl                 - our 5 medicines (the data)
  * ontology/IdmpOntology-1.4.0.rdf      - the IDMP ontology (the schema)
Putting them side by side lets queries use the ontology's knowledge,
e.g. that an ActiveIngredient is a kind of Ingredient (see query 05).
"""

import sys

import helpers


def main() -> None:
    only = sys.argv[1] if len(sys.argv) > 1 else None

    data_file = helpers.OUTPUT_DIR / "medicines.ttl"
    print("Loading our medicines data + the IDMP ontology into one graph...")
    graph = helpers.load_graph(data_file, helpers.ONTOLOGY_FILE)
    print(f"Loaded {len(graph):,} triples.\n")

    helpers.run_query_folder(graph, helpers.QUERIES_DIR / "medicines", only)


if __name__ == "__main__":
    main()
