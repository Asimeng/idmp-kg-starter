"""
Step 2 - Load the IDMP ontology with rdflib and run SPARQL queries on it.

Run from the project folder:

    python scripts/query_ontology.py          # run all queries in queries/ontology/
    python scripts/query_ontology.py 03       # run only the query whose file name starts with "03"

The queries themselves live in queries/ontology/*.rq. Each file starts with
comments explaining what it does. Open them in your editor, change them,
and re-run this script to see what happens. That's the best way to learn SPARQL.
"""

import sys

import helpers


def main() -> None:
    only = sys.argv[1] if len(sys.argv) > 1 else None

    print("Loading the IDMP ontology (takes a few seconds)...")
    graph = helpers.load_ontology()
    print(f"Loaded {len(graph):,} triples (an RDF 'triple' = one subject-predicate-object statement).\n")

    helpers.run_query_folder(graph, helpers.QUERIES_DIR / "ontology", only)


if __name__ == "__main__":
    main()
