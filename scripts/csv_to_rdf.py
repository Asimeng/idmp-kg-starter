"""
Step 3a - Convert a CSV of medicines into RDF (Turtle), using IDMP-O terms.

Run from the project folder:

    python scripts/csv_to_rdf.py                                  # data/medicines.csv -> output/medicines.ttl
    python scripts/csv_to_rdf.py data/medicines_with_errors.csv   # -> output/medicines_with_errors.ttl

The shape of the graph we build for EACH row of the CSV
-------------------------------------------------------

    product:MP001  (idmp-mprd:MedicinalProduct)
        |  cmns-col:comprises
        v
    pharmprod:MP001  (idmp-mprd:PharmaceuticalProduct)
        |-- idmp-mprd:hasDoseForm --------------> doseform:tablet  (idmp-mprd:AdministrableDoseForm)
        |-- idmp-mprd:hasRouteOfAdministration -> route:oral-use   (idmp-mprd:RouteOfAdministration)
        ^
        |  cmns-rlcmp:isManifestedIn
    ingredient:MP001-1  (idmp-sub:ActiveIngredient)   demo:strengthValue 500 ; demo:strengthUnit "mg"
        |  cmns-rlcmp:isPlayedBy
        v
    substance:paracetamol  (idmp-sub:Substance)

Why this shape? It follows the IDMP ontology (see docs/01 and query 4 in
queries/ontology): a medicinal product *comprises* a pharmaceutical product,
which *has* a dose form and a route; an ingredient is a *role* that a
substance *plays* in a pharmaceutical product.

Design rule: this script does NOT check the data. It copies what is in the
CSV into RDF, even if it's wrong (an empty cell is simply left out, a strength
of "five" is stored as text). Checking is the job of the SHACL shapes in
shapes/medicine_shapes.ttl (step 3b). Keeping "convert" and "check" separate
is a common, good practice in data pipelines.
"""

import csv
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

from rdflib import OWL, RDF, RDFS, XSD, Graph, Literal, Namespace
from rdflib.namespace import DCTERMS

import helpers

# ---------------------------------------------------------------------------
# Namespaces (an IRI prefix + a short nickname used in Turtle and SPARQL)
# ---------------------------------------------------------------------------
# Terms that come from the IDMP ontology:
IDMP_MPRD = Namespace("https://spec.pistoiaalliance.org/idmp/ontology/ISO/ISO11615-MedicinalProducts/")
IDMP_SUB = Namespace("https://spec.pistoiaalliance.org/idmp/ontology/ISO/ISO11238-Substances/")
# Terms that IDMP-O re-uses from the OMG "Commons" ontologies:
CMNS_COL = Namespace("https://www.omg.org/spec/Commons/Collections/")
CMNS_RLCMP = Namespace("https://www.omg.org/spec/Commons/RolesAndCompositions/")
# Our own namespaces. example.org is reserved for examples, so it never clashes with real data.
# One namespace per kind of thing keeps the Turtle file readable: product:MP001, substance:paracetamol
BASE = "https://example.org/idmp-demo/"
PRODUCT = Namespace(BASE + "product/")
PHARMPROD = Namespace(BASE + "pharmaceutical-product/")
INGREDIENT = Namespace(BASE + "ingredient/")
SUBSTANCE = Namespace(BASE + "substance/")
DOSEFORM = Namespace(BASE + "dose-form/")
ROUTE = Namespace(BASE + "route/")
DEMO = Namespace(BASE + "vocab/")  # our own small extra vocabulary (2 properties)


def slug(text: str) -> str:
    """Make text safe to use inside an IRI: 'Nasal spray, solution' -> 'nasal-spray-solution'."""
    return re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-")


def strength_literal(raw: str) -> Literal:
    """Store numbers as xsd:decimal. Anything else is kept as plain text, so SHACL can flag it."""
    try:
        return Literal(Decimal(raw), datatype=XSD.decimal)
    except InvalidOperation:
        return Literal(raw)


def new_graph() -> Graph:
    g = Graph()
    # Binding prefixes only affects how the Turtle file looks (short names instead of full IRIs).
    g.bind("idmp-mprd", IDMP_MPRD)
    g.bind("idmp-sub", IDMP_SUB)
    g.bind("cmns-col", CMNS_COL)
    g.bind("cmns-rlcmp", CMNS_RLCMP)
    g.bind("dct", DCTERMS)
    g.bind("product", PRODUCT)
    g.bind("pharmprod", PHARMPROD)
    g.bind("ingredient", INGREDIENT)
    g.bind("substance", SUBSTANCE)
    g.bind("doseform", DOSEFORM)
    g.bind("route", ROUTE)
    g.bind("demo", DEMO)

    # IDMP-O models strength in great detail (numerator/denominator quantities, units from
    # ISO 11240...). To keep this beginner project small we use two simple properties of
    # our own and describe them here, so anyone reading the data knows what they mean.
    g.add((DEMO.strengthValue, RDF.type, OWL.DatatypeProperty))
    g.add((DEMO.strengthValue, RDFS.label, Literal("strength value")))
    g.add((DEMO.strengthValue, RDFS.comment, Literal(
        "Simplified strength of an ingredient (a number). Stands in for idmp-mprd:hasStrength / idmp-mprd:Strength.")))
    g.add((DEMO.strengthUnit, RDF.type, OWL.DatatypeProperty))
    g.add((DEMO.strengthUnit, RDFS.label, Literal("strength unit")))
    g.add((DEMO.strengthUnit, RDFS.comment, Literal("Unit of demo:strengthValue, e.g. 'mg' or 'mg/mL'.")))
    return g


def add_row(g: Graph, row: dict) -> None:
    """Add the triples for one CSV row (one medicine) to the graph."""
    pid = row["product_id"].strip()

    product = PRODUCT[pid]
    pharma_product = PHARMPROD[pid]
    ingredient = INGREDIENT[f"{pid}-1"]  # "-1": first (and in this CSV, only) ingredient

    # 1. The medicinal product: what is authorised and sold, with its name.
    g.add((product, RDF.type, IDMP_MPRD.MedicinalProduct))
    g.add((product, DCTERMS.identifier, Literal(pid)))
    g.add((product, RDFS.label, Literal(row["product_name"].strip())))
    g.add((product, CMNS_COL.comprises, pharma_product))

    # 2. The pharmaceutical product: what is actually given to the patient.
    g.add((pharma_product, RDF.type, IDMP_MPRD.PharmaceuticalProduct))
    g.add((pharma_product, RDFS.label, Literal(f"{row['product_name'].strip()} (pharmaceutical product)")))

    if dose_form_name := row["dose_form"].strip():
        dose_form = DOSEFORM[slug(dose_form_name)]
        g.add((dose_form, RDF.type, IDMP_MPRD.AdministrableDoseForm))
        g.add((dose_form, RDFS.label, Literal(dose_form_name)))
        g.add((pharma_product, IDMP_MPRD.hasDoseForm, dose_form))

    if route_name := row["route"].strip():
        route = ROUTE[slug(route_name)]
        g.add((route, RDF.type, IDMP_MPRD.RouteOfAdministration))
        g.add((route, RDFS.label, Literal(route_name)))
        g.add((pharma_product, IDMP_MPRD.hasRouteOfAdministration, route))

    # 3. The ingredient: the *role* a substance plays inside the pharmaceutical product.
    g.add((ingredient, RDF.type, IDMP_SUB.ActiveIngredient))
    g.add((ingredient, CMNS_RLCMP.isManifestedIn, pharma_product))
    if (raw := row["strength_value"].strip()) != "":
        g.add((ingredient, DEMO.strengthValue, strength_literal(raw)))
    if unit := row["strength_unit"].strip():
        g.add((ingredient, DEMO.strengthUnit, Literal(unit)))

    # 4. The substance that plays the ingredient role. The same substance IRI is reused
    #    if several products contain it - that's how the graph gets connected.
    if substance_name := row["active_substance"].strip():
        substance = SUBSTANCE[slug(substance_name)]
        g.add((substance, RDF.type, IDMP_SUB.Substance))
        g.add((substance, RDFS.label, Literal(substance_name)))
        g.add((ingredient, CMNS_RLCMP.isPlayedBy, substance))


def csv_to_graph(csv_path: Path) -> Graph:
    """Read the CSV file and return an RDF graph with one medicinal product per row."""
    g = new_graph()
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            add_row(g, row)
    return g


def main() -> None:
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else helpers.DATA_DIR / "medicines.csv"
    output_path = helpers.OUTPUT_DIR / f"{csv_path.stem}.ttl"

    g = csv_to_graph(csv_path)

    helpers.OUTPUT_DIR.mkdir(exist_ok=True)
    g.serialize(destination=output_path, format="turtle")

    products = len(set(g.subjects(RDF.type, IDMP_MPRD.MedicinalProduct)))
    print(f"Read {csv_path}")
    print(f"Created {len(g)} triples describing {products} medicinal products")
    print(f"Saved  {output_path}")


if __name__ == "__main__":
    main()
