"""
Step 3b - Check the RDF data against the SHACL shapes with pySHACL.

Run from the project folder:

    python scripts/validate.py                                    # checks output/medicines.ttl
    python scripts/validate.py output/medicines_with_errors.ttl   # checks another file
    python scripts/validate.py output/medicines.ttl --full-report # also print pySHACL's raw report

The script prints PASS or FAIL. On FAIL it lists every problem: which
node (thing) broke which rule, on which property, and the rule's message.

It also sets the "exit code" (0 = pass, 1 = fail), so it can be used in
automated pipelines such as GitHub Actions.
"""

import sys
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace

import helpers

SH = Namespace("http://www.w3.org/ns/shacl#")
SHAPES_FILE = helpers.SHAPES_DIR / "medicine_shapes.ttl"


def validate_graph(data: Graph, shapes: Graph) -> tuple[bool, list[dict], str]:
    """Validate `data` against `shapes`.

    Returns (conforms, problems, full_report_text), where each problem is a dict
    with the keys: focus, path, value, message, constraint.
    """
    conforms, report_graph, report_text = validate(
        data_graph=data,
        shacl_graph=shapes,
        inference="none",       # check the data exactly as it is, no extra reasoning
        abort_on_first=False,   # report ALL problems, not just the first
    )

    problems = []
    for result in report_graph.subjects(predicate=SH.resultSeverity):
        problems.append({
            "focus": helpers.format_term(report_graph.value(result, SH.focusNode), data),
            "path": helpers.format_term(report_graph.value(result, SH.resultPath), data),
            "value": helpers.format_term(report_graph.value(result, SH.value), data),
            "message": str(report_graph.value(result, SH.resultMessage) or ""),
            "constraint": helpers.format_term(report_graph.value(result, SH.sourceConstraintComponent), report_graph)
                          .replace("sh:", "").replace("ConstraintComponent", ""),
        })
    problems.sort(key=lambda p: (p["focus"], p["path"], p["constraint"]))
    return conforms, problems, report_text


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    full_report = "--full-report" in sys.argv
    data_path = Path(args[0]) if args else helpers.OUTPUT_DIR / "medicines.ttl"

    data = helpers.load_graph(data_path)
    shapes = helpers.load_graph(SHAPES_FILE)
    conforms, problems, report_text = validate_graph(data, shapes)

    print(f"Data:   {data_path}")
    print(f"Shapes: {SHAPES_FILE.relative_to(helpers.PROJECT_ROOT).as_posix()}")
    print()
    if conforms:
        print("PASS - the data conforms to all SHACL shapes.")
    else:
        print(f"FAIL - {len(problems)} problem(s) found:\n")
        for i, p in enumerate(problems, 1):
            print(f"{i}. {p['focus']}")
            print(f"     property:   {p['path']}")
            if p["value"]:
                print(f"     bad value:  {p['value']}")
            print(f"     rule:       {p['constraint']}")
            print(f"     message:    {p['message']}")
    if full_report:
        print("\n--- full pySHACL report ---")
        print(report_text)
    return 0 if conforms else 1


if __name__ == "__main__":
    sys.exit(main())
