# Step 2: Load IDMP-O in Python and query it with SPARQL

**Goal:** load the ontology with **rdflib** and answer questions about it with **SPARQL**:
list classes, count products, and follow relationships.
**Time:** 45–60 minutes.

```bash
python scripts/query_ontology.py        # run all 5 queries
python scripts/query_ontology.py 03     # run just query 03
```

---

## 2.1 RDF in five minutes

Everything in an RDF file (and therefore in IDMP-O) is a list of **triples**: tiny 3-part statements

```
subject              predicate            object
─────────────────    ─────────────────    ──────────────────────
MedicinalProduct     rdf:type             owl:Class
MedicinalProduct     rdfs:label           "medicinal product"
MedicinalProduct     rdfs:subClassOf      ProductSpecification
```

- Each **thing** has a globally unique name called an **IRI** (it looks like a web address), e.g.
  `https://spec.pistoiaalliance.org/idmp/ontology/ISO/ISO11615-MedicinalProducts/MedicinalProduct`.
- Writing full IRIs is tiring, so we use **prefixes**: `idmp-mprd:` is short for
  `https://spec.pistoiaalliance.org/idmp/ontology/ISO/ISO11615-MedicinalProducts/`,
  so the IRI above becomes `idmp-mprd:MedicinalProduct`.
- Triples link up into a **graph**: the object of one triple is the subject of another.

The prefixes you'll meet in this project:

| Prefix | Stands for | Contains |
|--------|------------|----------|
| `idmp-mprd:` | `https://spec.pistoiaalliance.org/idmp/ontology/ISO/ISO11615-MedicinalProducts/` | medicinal products (ISO 11615) |
| `idmp-sub:` | `https://spec.pistoiaalliance.org/idmp/ontology/ISO/ISO11238-Substances/` | substances, ingredients (ISO 11238) |
| `cmns-col:`, `cmns-rlcmp:`, ... | `https://www.omg.org/spec/Commons/...` | general-purpose terms IDMP-O re-uses (comprises, isPlayedBy...) |
| `rdf:`, `rdfs:`, `owl:`, `skos:`, `xsd:` | W3C standards | type, label, subClassOf, Class, definition, datatypes |

## 2.2 Loading the ontology with rdflib

This is all it takes (simplified from [scripts/helpers.py](../scripts/helpers.py)):

```python
from rdflib import Graph

graph = Graph()                                     # an empty, in-memory graph
graph.parse("ontology/IdmpOntology-1.4.0.rdf")      # read the file (format guessed from .rdf -> RDF/XML)
print(len(graph))                                   # 14747 triples

result = graph.query("""
    SELECT ?label WHERE { ?class a <http://www.w3.org/2002/07/owl#Class> ;
                                 <http://www.w3.org/2000/01/rdf-schema#label> ?label }
    LIMIT 3
""")
for row in result:
    print(row.label)
```

Try it: start `python`, paste the lines in, and see what happens.

`scripts/query_ontology.py` does the same thing, but reads each query from a `.rq` file in
[queries/ontology/](../queries/ontology/) and prints the results as a table.

## 2.3 Anatomy of a SPARQL query

```sparql
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>      # 1. prefixes (abbreviations)

SELECT ?class ?label                                       # 2. which variables to show (like table columns)
WHERE {                                                    # 3. the PATTERN to look for
  ?class a owl:Class ;                                     #    "a" is short for rdf:type
         rdfs:label ?label .                               #    ";" = same subject, next predicate
  FILTER(...)                                              #    keep only some matches
}
ORDER BY ?label                                            # 4. sort
LIMIT 25                                                   # 5. at most 25 rows
```

The key idea: **the WHERE block is a triple pattern with blanks (`?variables`)**. SPARQL finds every
way to fill in the blanks so that all the triples exist in the graph. Each way is one result row.

---

## 2.4 The queries

Open each `.rq` file next to its output and read the comments at the top: they explain each line.

### Query 1: List classes → [01_list_classes.rq](../queries/ontology/01_list_classes.rq)

*"Which classes does IDMP-O define for medicinal products?"*

```sparql
SELECT ?class ?label
WHERE {
  ?class a owl:Class ;
         rdfs:label ?label .
  FILTER(STRSTARTS(STR(?class), "https://spec.pistoiaalliance.org/idmp/ontology/ISO/ISO11615-MedicinalProducts/"))
  FILTER(!langMatches(lang(?label), "en-GB"))
}
ORDER BY LCASE(STR(?label))
LIMIT 25
```

Output (abbreviated):

```
| class                                         | label                              |
| idmp-mprd:ActiveIngredientActiveMoiety...     | active ingredient active moiety ... |
| idmp-mprd:AdministrableDoseForm               | administrable dose form            |
| idmp-mprd:AuthorizedMedicinalProduct          | authorized medicinal product       |
| idmp-mprd:ClinicalTrial                       | clinical trial                     |
| idmp-mprd:CombinedPharmaceuticalDoseForm      | combined pharmaceutical dose form  |
...(25 rows)
```

💡 Some classes have a British and an American label ("authorised" / "authorized"), each tagged with a
language (`@en-GB`, `@en-US`). The `langMatches` filter keeps one of them.

### Query 2: Count products → [02_count_products.rq](../queries/ontology/02_count_products.rq)

*"What kinds of product are there, and how many products of each kind does the file contain?"*

```sparql
SELECT ?kind ?label (COUNT(DISTINCT ?product) AS ?numberOfProducts)
WHERE {
  ?kind rdfs:subClassOf idmp-mprd:ProductSpecification .
  OPTIONAL { ?kind rdfs:label ?label }
  OPTIONAL { ?product a ?kind }
}
GROUP BY ?kind ?label
```

Output:

```
| kind                                | label                       | numberOfProducts |
| idmp-sub:ManufacturedItem           | manufactured item           | 0                |
| idmp-mprd:MedicinalProduct          | medicinal product           | 0                |
| idmp-mprd:MedicinalProductContainer | medicinal product container | 0                |
| idmp-mprd:PackagedMedicinalProduct  | packaged medicinal product  | 0                |
| idmp-mprd:PharmaceuticalProduct     | pharmaceutical product      | 0                |
| idmp-sub:Substance                  | substance                   | 0                |
```

🎓 **The most important lesson of this step: every count is 0.**
An ontology is a **schema**. It defines *what a medicinal product is* (the **TBox**, "terminology box"),
not *which medicinal products exist* (the **ABox**, "assertion box", i.e. your data).
It's like a database's table definitions without any rows. In Step 3 you add 5 products, and the same kind
of query returns 5.

New SPARQL features: `COUNT` + `GROUP BY` (one row per group, with a count) and `OPTIONAL`
(keep the row even if that part doesn't match, which is how we get zeros instead of no rows).

### Query 3: Follow a relationship → [03_follow_a_relationship.rq](../queries/ontology/03_follow_a_relationship.rq)

*"What is a medicinal product connected to, and how?"*

In Protégé you saw restrictions like `hasName some MedicinalProductName`. In RDF, each one is stored as an
**anonymous node** (a "blank node") with two important triples:

```
MedicinalProduct  rdfs:subClassOf     _:r1
_:r1              owl:onProperty      cmns-dsg:hasName                 ← the relationship
_:r1              owl:someValuesFrom  idmp-mprd:MedicinalProductName   ← where it leads
```

So we follow `subClassOf` → restriction → `onProperty` / `someValuesFrom`:

```sparql
SELECT ?relationship ?target ?targetLabel
WHERE {
  idmp-mprd:MedicinalProduct rdfs:subClassOf ?restriction .
  ?restriction a owl:Restriction ;
               owl:onProperty ?relationship ;
               owl:someValuesFrom|owl:onClass ?target .
  FILTER(isIRI(?target))
  ...
}
```

Output (21 rows, abbreviated):

```
| relationship                       | target                                   | targetLabel                       |
| idmp-mprd:hasContraindication      | idmp-mprd:Contraindication               | contraindication                  |
| idmp-mprd:hasDoseForm              | idmp-mprd:CombinedPharmaceuticalDoseForm | combined pharmaceutical dose form |
| idmp-mprd:hasTherapeuticIndication | idmp-mprd:TherapeuticIndication          | therapeutic indication            |
| cmns-dsg:hasName                   | idmp-mprd:MedicinalProductName           | medicinal product name            |
| cmns-id:isIdentifiedBy             | idmp-mprd:MedicinalProductIdentifier     | medicinal product identifier      |
...
```

New SPARQL feature: `owl:someValuesFrom|owl:onClass` means "either of these predicates" (the `|` is
OR in a *property path*).

### Query 4: Follow a chain of relationships → [04_follow_a_chain.rq](../queries/ontology/04_follow_a_chain.rq)

*"A medicinal product comprises parts. Which dose form does each part have?"* This takes two hops:

```
MedicinalProduct ──comprises──▶ (ManufacturedItem or PharmaceuticalProduct) ──hasDoseForm──▶ ?
```

Output:

```
| part                            | doseFormClass                   | doseFormLabel           |
| idmp-sub:ManufacturedItem       | idmp-mprd:ManufacturedDoseForm  | manufactured dose form  |
| idmp-mprd:PharmaceuticalProduct | idmp-mprd:AdministrableDoseForm | administrable dose form |
```

🎓 This is IDMP's distinction between what the factory makes (*manufactured dose form*, e.g.
"powder for oral suspension") and what the patient takes (*administrable dose form*, e.g. "oral suspension"
after adding water). The mini-project uses the **administrable** dose form.

New SPARQL feature: `owl:unionOf/rdf:rest*/rdf:first` walks through an RDF **list** (OWL stores
"A or B" as a list). The `*` means "repeat zero or more times".

### Query 5 (bonus): Definitions → [05_bonus_key_class_definitions.rq](../queries/ontology/05_bonus_key_class_definitions.rq)

Fetches the official `skos:definition` and parent class of the four key classes, using `VALUES` to
list several fixed starting points at once. It's a good one to compare with your Protégé notes.

---

## 2.5 Exercises

Edit the `.rq` files (or copy them to new ones, e.g. `06_my_query.rq`) and re-run the script.

1. In query 1, list the classes of the **substances** module (`ISO11238-Substances`) instead.
2. In query 3, replace `idmp-mprd:MedicinalProduct` with `idmp-mprd:PharmaceuticalProduct`.
   You should find `hasRouteOfAdministration` and `hasDoseForm`.
3. Write a query that counts **all** classes: `SELECT (COUNT(DISTINCT ?c) AS ?n) WHERE { ?c a owl:Class FILTER(isIRI(?c)) }`.
4. Find every subclass of `idmp-sub:Substance` at **any depth**. Hint: `?c rdfs:subClassOf+ idmp-sub:Substance`
   (`+` = one or more hops).
5. Find all object properties whose label contains "dose":
   `?p a owl:ObjectProperty ; rdfs:label ?l . FILTER(CONTAINS(?l, "dose"))`.

<details>
<summary>Answers (click to open)</summary>

1. ~225 substance-related classes (remove `LIMIT` to see them all).
2. `comprises`, `hasDoseForm`, `hasRouteOfAdministration`, `hasUnitOfPresentation`, `isCharacterizedBy`,
   `isDefinedIn`, `isDescribedBy`, `specifies` (the last few have Commons prefixes).
3. **463** named classes in the merged file. (Protégé's *Active ontology → Metrics* shows more, because it
   also counts the classes in the imported OMG Commons ontologies.)
4. **19** classes, e.g. `ChemicalSubstance`, `ProteinSubstance`, `Mixture`, `Salt`, `Sugar`.
5. Just one: `has dose form`.

</details>

✅ **Done.** Next: [Step 3: the mini-project](03-mini-project.md).
