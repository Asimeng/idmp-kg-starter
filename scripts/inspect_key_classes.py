"""
Step 1 (companion) - Print the four key IDMP classes the way Protégé shows them.

Run from the project folder:

    python scripts/inspect_key_classes.py

Use this side by side with Protégé (see docs/01-explore-in-protege.md):
for each class it prints the same things you see in Protégé's
"Annotations" and "Description" panels:

  * label and definition          (Annotations panel)
  * parent classes  ("SubClass Of") (Description panel)
  * restrictions, e.g. "hasDoseForm max 1 CombinedPharmaceuticalDoseForm"
  * direct child classes          (Class hierarchy panel)

It is also a fallback if you cannot install Protégé on your computer.
"""

from rdflib import OWL, RDFS, BNode, Graph, Namespace, URIRef
from rdflib.collection import Collection

import helpers

SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
MPRD = Namespace("https://spec.pistoiaalliance.org/idmp/ontology/ISO/ISO11615-MedicinalProducts/")
SUB = Namespace("https://spec.pistoiaalliance.org/idmp/ontology/ISO/ISO11238-Substances/")

KEY_CLASSES = [
    MPRD.MedicinalProduct,
    SUB.Ingredient,
    SUB.Substance,
    MPRD.PharmaceuticalDoseForm,
]


def short(node) -> str:
    """Local name of an IRI: .../ISO11615-MedicinalProducts/MedicinalProduct -> MedicinalProduct"""
    return str(node).rstrip("/").rsplit("/", 1)[-1].rsplit("#", 1)[-1]


def render(g: Graph, node) -> str:
    """Render an OWL class expression in (roughly) Protégé's Manchester syntax."""
    if isinstance(node, URIRef):
        return short(node)

    # "A or B" / "A and B"
    for keyword, word in ((OWL.unionOf, " or "), (OWL.intersectionOf, " and ")):
        members = g.value(node, keyword)
        if members is not None:
            return "(" + word.join(render(g, m) for m in Collection(g, members)) + ")"

    # Property restrictions, e.g. "hasDoseForm some AdministrableDoseForm"
    prop = g.value(node, OWL.onProperty)
    if prop is not None:
        p = short(prop)
        filler = g.value(node, OWL.onClass) or g.value(node, OWL.onDataRange)
        filler_text = render_nested(g, filler) if filler is not None else ""
        if (v := g.value(node, OWL.someValuesFrom)) is not None:
            return f"{p} some {render_nested(g, v)}"
        if (v := g.value(node, OWL.allValuesFrom)) is not None:
            return f"{p} only {render_nested(g, v)}"
        if (v := g.value(node, OWL.hasValue)) is not None:
            return f"{p} value {render(g, v)}"
        for card, word in (
            (OWL.qualifiedCardinality, "exactly"),
            (OWL.minQualifiedCardinality, "min"),
            (OWL.maxQualifiedCardinality, "max"),
            (OWL.cardinality, "exactly"),
            (OWL.minCardinality, "min"),
            (OWL.maxCardinality, "max"),
        ):
            if (v := g.value(node, card)) is not None:
                return f"{p} {word} {v} {filler_text}".strip()
    return "[anonymous class]" if isinstance(node, BNode) else str(node)


def render_nested(g: Graph, node) -> str:
    """Like render(), but puts brackets around a nested restriction so it reads clearly."""
    text = render(g, node)
    if isinstance(node, BNode) and not text.startswith("("):
        text = f"({text})"
    return text


def describe(g: Graph, cls: URIRef) -> None:
    label = g.value(cls, RDFS.label)
    definition = g.value(cls, SKOS.definition)

    named_parents = sorted(short(p) for p in g.objects(cls, RDFS.subClassOf) if isinstance(p, URIRef))
    restrictions = sorted(render(g, p) for p in g.objects(cls, RDFS.subClassOf) if isinstance(p, BNode))
    children = sorted(short(c) for c in g.subjects(RDFS.subClassOf, cls) if isinstance(c, URIRef))

    print("=" * 78)
    print(f"CLASS       {short(cls)}")
    print(f"IRI         {cls}")
    print(f"label       {label}")
    print(f"definition  {definition}")
    print(f"\nSubClass Of (named parents): {', '.join(named_parents) or '-'}")
    print(f"\nSubClass Of (restrictions) - {len(restrictions)} in total:")
    for r in restrictions:
        print(f"   - {r}")
    print(f"\nDirect subclasses: {', '.join(children) or '-'}\n")


def main() -> None:
    g = helpers.load_ontology()
    print(f"Loaded the IDMP ontology: {len(g):,} triples\n")
    for cls in KEY_CLASSES:
        describe(g, cls)


if __name__ == "__main__":
    main()
