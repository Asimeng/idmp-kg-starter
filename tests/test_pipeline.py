"""
Automated checks for the project. Run them with:

    python -m pytest

Each test_... function is one check. pytest reports which ones pass or fail.
Tests that need the IDMP ontology are skipped until you have downloaded it
(python scripts/download_ontology.py).
"""

import pytest
from rdflib import RDF

import csv_to_rdf
import helpers
import validate

needs_ontology = pytest.mark.skipif(
    not helpers.ONTOLOGY_FILE.exists(),
    reason="IDMP ontology not downloaded yet (run scripts/download_ontology.py)",
)


@pytest.fixture(scope="module")
def medicines():
    return csv_to_rdf.csv_to_graph(helpers.DATA_DIR / "medicines.csv")


@pytest.fixture(scope="module")
def shapes():
    return helpers.load_graph(validate.SHAPES_FILE)


def run(graph, query_file):
    _, query = helpers.read_query_file(query_file)
    return list(graph.query(query))


# --- Step 3a: CSV -> RDF ---------------------------------------------------

def test_csv_becomes_five_medicinal_products(medicines):
    products = set(medicines.subjects(RDF.type, csv_to_rdf.IDMP_MPRD.MedicinalProduct))
    assert len(products) == 5


def test_shared_dose_form_is_one_node(medicines):
    # MP001 and MP004 are both tablets -> they must point at the same dose-form node
    tablet = csv_to_rdf.DOSEFORM["tablet"]
    users = set(medicines.subjects(csv_to_rdf.IDMP_MPRD.hasDoseForm, tablet))
    assert users == {csv_to_rdf.PHARMPROD["MP001"], csv_to_rdf.PHARMPROD["MP004"]}


# --- Step 3b: SHACL ---------------------------------------------------------

def test_clean_data_passes_shacl(medicines, shapes):
    conforms, problems, _ = validate.validate_graph(medicines, shapes)
    assert conforms, problems


def test_bad_data_fails_shacl_with_the_expected_problems(shapes):
    bad = csv_to_rdf.csv_to_graph(helpers.DATA_DIR / "medicines_with_errors.csv")
    conforms, problems, _ = validate.validate_graph(bad, shapes)
    assert not conforms
    found = {(p["focus"], p["constraint"]) for p in problems}
    assert found == {
        ("ingredient:MP006-1", "MinCount"),       # no substance
        ("ingredient:MP007-1", "MinExclusive"),   # negative strength
        ("ingredient:MP008-1", "Datatype"),       # "five" is not a number
        ("ingredient:MP008-1", "MinExclusive"),   # ...so it can't be compared with 0 either
        ("ingredient:MP009-1", "In"),             # unit "kg" not allowed
        ("pharmprod:MP10", "MinCount"),           # no dose form
        ("product:MP10", "Pattern"),              # ID not like MP001
    }


# --- Step 3c: SPARQL on the medicines ---------------------------------------

def test_count_products(medicines):
    rows = run(medicines, helpers.QUERIES_DIR / "medicines" / "01_count_products.rq")
    assert int(rows[0][0]) == 5


def test_strong_oral_products(medicines):
    rows = run(medicines, helpers.QUERIES_DIR / "medicines" / "04_filter_strength_and_route.rq")
    assert [str(r.id) for r in rows] == ["MP004", "MP001"]


# --- Steps 2 and 3c with the real ontology ----------------------------------

@needs_ontology
def test_ontology_contains_classes_but_no_products():
    ontology = helpers.load_ontology()
    rows = run(ontology, helpers.QUERIES_DIR / "ontology" / "02_count_products.rq")
    kinds = {helpers.format_term(r.kind, ontology) for r in rows}
    assert "idmp-mprd:MedicinalProduct" in kinds
    assert all(int(r.numberOfProducts) == 0 for r in rows)


@needs_ontology
def test_ontology_dose_form_chain():
    ontology = helpers.load_ontology()
    rows = run(ontology, helpers.QUERIES_DIR / "ontology" / "04_follow_a_chain.rq")
    pairs = {(helpers.format_term(r.part, ontology), helpers.format_term(r.doseFormClass, ontology)) for r in rows}
    assert ("idmp-mprd:PharmaceuticalProduct", "idmp-mprd:AdministrableDoseForm") in pairs


@needs_ontology
def test_ontology_lets_us_find_ingredients_by_superclass(medicines):
    graph = helpers.load_ontology() + medicines
    rows = run(graph, helpers.QUERIES_DIR / "medicines" / "05_use_the_ontology.rq")
    assert (int(rows[0].directMatches), int(rows[0].viaClassHierarchy)) == (0, 5)
