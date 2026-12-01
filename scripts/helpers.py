"""
Small helper functions shared by the other scripts in this folder.

You don't need to run this file directly. The other scripts import it with
`import helpers` (Python finds it because it sits in the same folder).
"""

from pathlib import Path

from rdflib import Graph, Literal, URIRef

# ---------------------------------------------------------------------------
# Where things live in the project
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ONTOLOGY_FILE = PROJECT_ROOT / "ontology" / "IdmpOntology-1.4.0.rdf"
DATA_DIR = PROJECT_ROOT / "data"
SHAPES_DIR = PROJECT_ROOT / "shapes"
QUERIES_DIR = PROJECT_ROOT / "queries"
OUTPUT_DIR = PROJECT_ROOT / "output"


# ---------------------------------------------------------------------------
# Loading RDF files
# ---------------------------------------------------------------------------
def load_graph(*paths) -> Graph:
    """Read one or more RDF files into a single rdflib Graph.

    rdflib guesses the file format from the extension:
    `.rdf` / `.owl` -> RDF/XML,  `.ttl` -> Turtle.
    """
    graph = Graph()
    for path in paths:
        path = Path(path)
        if not path.exists():
            hint = ""
            if path == ONTOLOGY_FILE:
                hint = "\nHint: download it first with:  python scripts/download_ontology.py"
            elif path.parent == OUTPUT_DIR:
                hint = "\nHint: create it first with:  python scripts/csv_to_rdf.py"
            raise SystemExit(f"File not found: {path}{hint}")
        graph.parse(path)
    return graph


def load_ontology() -> Graph:
    """Read the IDMP ontology (downloaded by scripts/download_ontology.py)."""
    return load_graph(ONTOLOGY_FILE)


# ---------------------------------------------------------------------------
# Running SPARQL queries stored in .rq files
# ---------------------------------------------------------------------------
def read_query_file(path: Path) -> tuple[str, str]:
    """Return (explanation, query_text) for a .rq file.

    By convention, every .rq file in this project starts with a block of
    `#` comment lines that explains what the query does. We print that
    block above the results so the output is self-explanatory.
    """
    text = Path(path).read_text(encoding="utf-8")
    explanation_lines = []
    for line in text.splitlines():
        if not line.startswith("#"):
            break
        comment = line[1:]  # drop the leading "#"
        if comment.startswith(" "):
            comment = comment[1:]  # and one space after it, if present
        explanation_lines.append(comment.rstrip())
    return "\n".join(explanation_lines), text


def format_term(term, graph: Graph) -> str:
    """Turn an RDF term into short, readable text for printing.

    - IRIs are shortened with prefixes, e.g.
      https://spec.pistoiaalliance.org/.../ISO11615-MedicinalProducts/MedicinalProduct
      becomes  idmp-mprd:MedicinalProduct
    - Literals (plain values like "paracetamol" or 500) are shown as-is.
    """
    if term is None:
        return ""
    if isinstance(term, URIRef):
        # Find the longest known namespace that the IRI starts with, e.g.
        # https://example.org/idmp-demo/product/MP001 -> data:product/MP001
        best_prefix, best_ns = None, ""
        for prefix, namespace in graph.namespaces():
            if prefix and str(term).startswith(str(namespace)) and len(namespace) > len(best_ns):
                best_prefix, best_ns = prefix, str(namespace)
        if best_prefix is not None:
            return f"{best_prefix}:{str(term)[len(best_ns):]}"
        return str(term)
    if isinstance(term, Literal):
        return str(term)
    return str(term)  # blank nodes


def print_table(result, graph: Graph, max_width: int = 60) -> None:
    """Print SPARQL SELECT results as a simple text table."""
    headers = [str(v) for v in result.vars]
    rows = [[format_term(row[v], graph) for v in result.vars] for row in result]

    # Cut very long cells so the table stays readable in a terminal.
    rows = [[c if len(c) <= max_width else c[: max_width - 3] + "..." for c in r] for r in rows]

    widths = [max([len(h)] + [len(r[i]) for r in rows]) for i, h in enumerate(headers)]
    line = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    print(line)
    print("| " + " | ".join(h.ljust(w) for h, w in zip(headers, widths)) + " |")
    print(line)
    for r in rows:
        print("| " + " | ".join(c.ljust(w) for c, w in zip(r, widths)) + " |")
    print(line)
    print(f"({len(rows)} row{'s' if len(rows) != 1 else ''})")


def run_query_file(graph: Graph, path: Path):
    """Run the SPARQL query in `path` against `graph`, print and return the rows."""
    explanation, query = read_query_file(path)
    print("=" * 78)
    print(f"QUERY: {Path(path).relative_to(PROJECT_ROOT).as_posix()}")
    print("-" * 78)
    print(explanation)
    print()
    result = graph.query(query)
    print_table(result, graph)
    print()
    return list(result)


def run_query_folder(graph: Graph, folder: Path, only: str | None = None) -> None:
    """Run every .rq file in `folder` in name order (or just the one named `only`)."""
    files = sorted(Path(folder).glob("*.rq"))
    if only:
        files = [f for f in files if f.name.startswith(only) or f.name == only]
        if not files:
            raise SystemExit(f"No query file in {folder} matches '{only}'.")
    for f in files:
        run_query_file(graph, f)
