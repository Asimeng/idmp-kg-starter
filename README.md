# IDMP Knowledge Graph Starter

A beginner-friendly, hands-on introduction to **pharma knowledge graphs** using the public
**IDMP Ontology (IDMP-O)** from the Pistoia Alliance, plus Python (`rdflib`, `pySHACL`), SPARQL and SHACL.

## What you will do

| # | Task | Tools | Guide |
|---|------|-------|-------|
| 0 | Set up Python and download the ontology | Python, pip | [docs/00-setup.md](docs/00-setup.md) |
| 1 | Open IDMP-O and look at the main classes: *medicinal product, ingredient, substance, dose form* | Protégé | [docs/01-explore-in-protege.md](docs/01-explore-in-protege.md) |
| 2 | Load the ontology in Python and run SPARQL queries: list classes, count products, follow a relationship | rdflib, SPARQL | [docs/02-sparql-on-the-ontology.md](docs/02-sparql-on-the-ontology.md) |
| 3 | Mini-project: turn a CSV of 5 made-up medicines into RDF, check it with SHACL, query it with SPARQL | rdflib, pySHACL, SPARQL | [docs/03-mini-project.md](docs/03-mini-project.md) |
| 4 | Put the project on GitHub | Git, GitHub | [docs/04-publish-to-github.md](docs/04-publish-to-github.md) |

New to the vocabulary (triple, IRI, class, SHACL shape...)? Keep the [glossary](docs/glossary.md) open in a second tab.

## The pipeline at a glance

```mermaid
flowchart LR
    A[IDMP-O ontology<br/>.rdf from GitHub] -->|Protégé| B(Explore classes<br/>by eye)
    A -->|rdflib + SPARQL| C(Query the<br/>ontology)
    D[medicines.csv<br/>5 made-up medicines] -->|csv_to_rdf.py| E[medicines.ttl<br/>RDF using IDMP-O terms]
    S[medicine_shapes.ttl<br/>SHACL rules] --> F
    E -->|validate.py<br/>pySHACL| F{PASS / FAIL<br/>report}
    E --> G(query_medicines.py<br/>SPARQL)
    A --> G
```

## Quick start (if you already know Python)

```bash
python -m venv .venv
# Windows:        .venv\Scripts\activate
# macOS / Linux:  source .venv/bin/activate
python -m pip install -r requirements.txt

python scripts/download_ontology.py        # Step 0: fetch IDMP-O v1.4.0 (checksum verified)
python scripts/inspect_key_classes.py      # Step 1: the 4 key classes, as Protégé shows them
python scripts/query_ontology.py           # Step 2: SPARQL on the ontology
python scripts/csv_to_rdf.py               # Step 3a: CSV -> RDF
python scripts/validate.py                 # Step 3b: SHACL check  -> PASS
python scripts/csv_to_rdf.py data/medicines_with_errors.csv
python scripts/validate.py output/medicines_with_errors.ttl   # -> FAIL, 7 problems explained
python scripts/query_medicines.py          # Step 3c: SPARQL on our data + the ontology
python -m pytest                           # automated checks (9 tests)
```

## Project layout

```
.
├── README.md                  <- you are here
├── requirements.txt           <- Python packages (rdflib, pyshacl, pytest)
├── docs/                      <- step-by-step guides (start with 00-setup.md)
├── ontology/                  <- IDMP-O is downloaded here (not committed to Git)
├── data/
│   ├── medicines.csv              <- 5 made-up medicines (clean)
│   └── medicines_with_errors.csv  <- 5 more, each with a deliberate mistake
├── shapes/
│   └── medicine_shapes.ttl    <- SHACL rules the data must follow
├── queries/
│   ├── ontology/*.rq          <- SPARQL queries for step 2
│   └── medicines/*.rq         <- SPARQL queries for step 3
├── scripts/                   <- the Python scripts you run (each one is commented)
├── output/                    <- files the scripts generate (not committed to Git)
├── tests/                     <- automated checks (python -m pytest)
└── .github/workflows/         <- GitHub runs the pipeline + tests on every push
```

## What you'll learn along the way

- An **ontology** defines concepts and relationships (the *schema*). IDMP-O contains 0 actual medicines,
  and query 2 proves it.
- How IDMP-O models a medicine: a **medicinal product** *comprises* a **pharmaceutical product**,
  which *has* a **dose form**. An **ingredient** is a *role* that a **substance** *plays*.
- **SPARQL** finds patterns in a graph, and can follow relationships across several hops without writing joins.
- **SHACL** checks data against rules (like a data-quality inspector), which OWL alone does not do.
- Why you load the ontology *next to* your data: queries can then use its class hierarchy.

## Credits and licence

- **IDMP Ontology v1.4.0** © EDM Council, Inc. and Pistoia Alliance, Inc., released under the MIT licence:
  <https://github.com/Pistoia-Alliance-Inc/Pistoia-Alliance-Ontologies/tree/main/IDMP-O>.
  More background: <https://www.pistoiaalliance.org/project/idmp-o/>.
- The medicines in `data/` are **made up** for learning purposes. The product names (all ending in "-xample")
  are fictional, and the strengths are illustrative only, so they are not medical information.
