# Step 3: Mini-project: CSV → RDF → SHACL → SPARQL

**Goal:** take a small spreadsheet of 5 made-up medicines and
**(a)** turn it into an RDF knowledge graph that uses IDMP-O terms,
**(b)** check its quality with SHACL, and
**(c)** answer questions about it with SPARQL.
**Time:** 1–2 hours.

```bash
python scripts/csv_to_rdf.py          # (a) data/medicines.csv  ->  output/medicines.ttl
python scripts/validate.py            # (b) SHACL check          ->  PASS
python scripts/query_medicines.py     # (c) 5 SPARQL queries
```

This is the most common real-world knowledge-graph workflow, in miniature:
**map** existing tabular data onto an ontology → **validate** it → **query** it.

---

## 3.1 The input: a CSV file

[data/medicines.csv](../data/medicines.csv): one row per medicine.

| product_id | product_name | active_substance | strength_value | strength_unit | dose_form | route |
|---|---|---|---|---|---|---|
| MP001 | Paraxample 500 mg tablets | paracetamol | 500 | mg | tablet | oral use |
| MP002 | Ibuxample 200 mg film-coated tablets | ibuprofen | 200 | mg | film-coated tablet | oral use |
| MP003 | Amoxample 250 mg/5 mL oral suspension | amoxicillin | 50 | mg/mL | oral suspension | oral use |
| MP004 | Metxample 850 mg tablets | metformin hydrochloride | 850 | mg | tablet | oral use |
| MP005 | Nasxample 1 mg/mL nasal spray | xylometazoline hydrochloride | 1 | mg/mL | nasal spray, solution | nasal use |

The products are fictional (every name ends in "-xample"). The substances are real, but nothing here is
medical information.

## 3.2 Design the graph (the "mapping")

Before writing code, decide **which IDMP-O class each column becomes, and which property links them**.
We use what we learned in Steps 1 and 2:

| CSV column(s) | Becomes | IDMP-O term |
|---|---|---|
| `product_id`, `product_name` | a **medicinal product** (with ID and name) | `idmp-mprd:MedicinalProduct`, `dct:identifier`, `rdfs:label` |
| *(implicit)* | the **pharmaceutical product** it comprises | `idmp-mprd:PharmaceuticalProduct`, `cmns-col:comprises` |
| `dose_form` | an **administrable dose form** | `idmp-mprd:AdministrableDoseForm`, `idmp-mprd:hasDoseForm` |
| `route` | a **route of administration** | `idmp-mprd:RouteOfAdministration`, `idmp-mprd:hasRouteOfAdministration` |
| *(implicit)* | the **active ingredient** role | `idmp-sub:ActiveIngredient`, `cmns-rlcmp:isManifestedIn` |
| `active_substance` | the **substance** playing that role | `idmp-sub:Substance`, `cmns-rlcmp:isPlayedBy` |
| `strength_value`, `strength_unit` | the ingredient's strength | `demo:strengthValue`, `demo:strengthUnit` *(our own, see below)* |

Here is what **one row** (MP001) becomes:

```mermaid
flowchart TB
    P["product:MP001<br/><i>idmp-mprd:MedicinalProduct</i><br/>label: Paraxample 500 mg tablets<br/>identifier: MP001"]
    PP["pharmprod:MP001<br/><i>idmp-mprd:PharmaceuticalProduct</i>"]
    DF["doseform:tablet<br/><i>idmp-mprd:AdministrableDoseForm</i>"]
    R["route:oral-use<br/><i>idmp-mprd:RouteOfAdministration</i>"]
    I["ingredient:MP001-1<br/><i>idmp-sub:ActiveIngredient</i><br/>strengthValue: 500<br/>strengthUnit: mg"]
    S["substance:paracetamol<br/><i>idmp-sub:Substance</i>"]

    P -- "cmns-col:comprises" --> PP
    PP -- "idmp-mprd:hasDoseForm" --> DF
    PP -- "idmp-mprd:hasRouteOfAdministration" --> R
    I -- "cmns-rlcmp:isManifestedIn" --> PP
    I -- "cmns-rlcmp:isPlayedBy" --> S
```

**Design decisions worth noticing:**

1. **Shared things get one node.** MP001 and MP004 are both tablets, so both point at the *same*
   `doseform:tablet` node. Four products share `route:oral-use`. That's what turns 5 separate rows into
   a connected **graph**, and it's why query 3 below can group by dose form.
2. **IRIs for our own data** live under `https://example.org/idmp-demo/` (`example.org` is reserved for
   examples). Each kind of thing has its own prefix (`product:`, `substance:`, ...) so the file is easy to read.
3. **A deliberate simplification: strength.** IDMP-O models strength precisely (`idmp-mprd:hasStrength` →
   `Strength` → numerator and denominator quantities with ISO 11240 units). That's too much for a first
   project, so we use two simple properties of our own, `demo:strengthValue` and `demo:strengthUnit`,
   and describe them in the output file. Adding your own small vocabulary next to a standard ontology is
   normal practice; just give it its own namespace (here `demo:`) so nobody confuses it with IDMP-O.
4. **Real IDMP data would use controlled vocabularies**: EDQM Standard Terms for dose forms and routes,
   official substance identifiers (e.g. GSRS/UNII, EU SPOR SMS) instead of our made-up IRIs.
   See *Going further* below.

## 3.3 (a) Convert: [scripts/csv_to_rdf.py](../scripts/csv_to_rdf.py)

The heart of the script, for one row (simplified):

```python
product   = PRODUCT[pid]                 # e.g. product:MP001
pharma    = PHARMPROD[pid]               # e.g. pharmprod:MP001
ingred    = INGREDIENT[f"{pid}-1"]       # e.g. ingredient:MP001-1

g.add((product, RDF.type, IDMP_MPRD.MedicinalProduct))     # one triple = one g.add(...)
g.add((product, RDFS.label, Literal(row["product_name"])))
g.add((product, CMNS_COL.comprises, pharma))

g.add((pharma, RDF.type, IDMP_MPRD.PharmaceuticalProduct))
g.add((pharma, IDMP_MPRD.hasDoseForm, DOSEFORM[slug(row["dose_form"])]))
...
g.add((ingred, CMNS_RLCMP.isPlayedBy, SUBSTANCE[slug(row["active_substance"])]))
```

`slug()` turns text into something safe for an IRI: `"nasal spray, solution"` → `nasal-spray-solution`.

Run it:

```
$ python scripts/csv_to_rdf.py
Read data/medicines.csv
Created 93 triples describing 5 medicinal products
Saved  output/medicines.ttl
```

Open `output/medicines.ttl` in your editor. It's written in **Turtle**, the most human-friendly RDF format:

```turtle
@prefix idmp-mprd: <https://spec.pistoiaalliance.org/idmp/ontology/ISO/ISO11615-MedicinalProducts/> .
@prefix idmp-sub: <https://spec.pistoiaalliance.org/idmp/ontology/ISO/ISO11238-Substances/> .
@prefix product: <https://example.org/idmp-demo/product/> .
...

product:MP001 a idmp-mprd:MedicinalProduct ;
    rdfs:label "Paraxample 500 mg tablets" ;
    dct:identifier "MP001" ;
    cmns-col:comprises pharmprod:MP001 .

pharmprod:MP001 a idmp-mprd:PharmaceuticalProduct ;
    rdfs:label "Paraxample 500 mg tablets (pharmaceutical product)" ;
    idmp-mprd:hasDoseForm doseform:tablet ;
    idmp-mprd:hasRouteOfAdministration route:oral-use .

ingredient:MP001-1 a idmp-sub:ActiveIngredient ;
    demo:strengthUnit "mg" ;
    demo:strengthValue 500.0 ;
    cmns-rlcmp:isManifestedIn pharmprod:MP001 ;
    cmns-rlcmp:isPlayedBy substance:paracetamol .

substance:paracetamol a idmp-sub:Substance ;
    rdfs:label "paracetamol" .
```

Turtle reading guide: `a` = "is of type", `;` = "same subject, next property", `.` = end of the statement.

> **Design rule:** the converter does **not** check the data. An empty cell is simply left out; a strength
> of "five" is stored as text. Checking is a separate step (SHACL). Keeping "convert" and "check" apart
> makes each one simpler, and the checks can be reused for data that comes from anywhere.

## 3.4 (b) Validate with SHACL: [shapes/medicine_shapes.ttl](../shapes/medicine_shapes.ttl)

### What is SHACL?

**SHACL** (Shapes Constraint Language, a W3C standard) describes what *valid data* looks like.
A **shape** is a set of rules for one kind of thing. One rule from our file:

```turtle
shape:PharmaceuticalProductShape
    a sh:NodeShape ;
    sh:targetClass idmp-mprd:PharmaceuticalProduct ;       # check every pharmaceutical product...
    sh:property [
        sh:path idmp-mprd:hasDoseForm ;                    # ...look at its dose form...
        sh:minCount 1 ;                                    # ...there must be at least one
        sh:maxCount 1 ;                                    # ...and at most one
        sh:class idmp-mprd:AdministrableDoseForm ;         # ...and it must be an administrable dose form
        sh:message "A pharmaceutical product needs exactly one administrable dose form (e.g. tablet)." ;
    ] .
```

Our shapes check:

| Shape (target) | Rules |
|---|---|
| MedicinalProduct | exactly 1 ID matching `MP` + 3 digits; exactly 1 non-empty name; comprises ≥ 1 pharmaceutical product |
| PharmaceuticalProduct | exactly 1 administrable dose form; ≥ 1 route; ≥ 1 ingredient (uses an *inverse path*) |
| ActiveIngredient | exactly 1 substance; exactly 1 pharmaceutical product; strength is one positive `xsd:decimal`; unit is one of a fixed list |
| Substance | has a name |

### "Doesn't the ontology already say that?" OWL vs SHACL

IDMP-O does say `PharmaceuticalProduct hasDoseForm exactly 1 AdministrableDoseForm`. But OWL and SHACL
read rules differently:

| | **OWL** (the ontology) | **SHACL** (the shapes) |
|---|---|---|
| Purpose | describe what's *true* about a domain, so a reasoner can **infer** new facts | describe what *acceptable data* looks like, so a validator can **reject** bad data |
| A dose form is missing | "It must exist; we just don't know it yet." No error. (*open world*) | "It isn't in the data." **Violation.** (*closed world*) |
| Good for | shared meaning, classification, integration | data quality gates, pipelines, APIs |

In practice you use **both**: the ontology for meaning, SHACL for quality.

### Run it on the clean data

```
$ python scripts/validate.py
Data:   output/medicines.ttl
Shapes: shapes/medicine_shapes.ttl

PASS - the data conforms to all SHACL shapes.
```

### Run it on data with mistakes

[data/medicines_with_errors.csv](../data/medicines_with_errors.csv) contains 5 more products, each with
a deliberate mistake:

| Row | Mistake |
|---|---|
| MP006 | active substance left empty |
| MP007 | strength is `-10` |
| MP008 | strength is the word `five` |
| MP009 | unit is `kg` |
| MP10 | ID has only 2 digits **and** the dose form is empty |

```
$ python scripts/csv_to_rdf.py data/medicines_with_errors.csv
$ python scripts/validate.py output/medicines_with_errors.ttl

FAIL - 7 problem(s) found:

1. ingredient:MP006-1
     property:   cmns-rlcmp:isPlayedBy
     rule:       MinCount
     message:    An active ingredient must be played by exactly one substance.
2. ingredient:MP007-1
     property:   demo:strengthValue
     bad value:  -10.0
     rule:       MinExclusive
     message:    Strength must be one positive number (xsd:decimal), e.g. 500.
3. ingredient:MP008-1
     property:   demo:strengthValue
     bad value:  five
     rule:       Datatype
     message:    Strength must be one positive number (xsd:decimal), e.g. 500.
4. ingredient:MP008-1
     property:   demo:strengthValue
     bad value:  five
     rule:       MinExclusive
     message:    Strength must be one positive number (xsd:decimal), e.g. 500.
5. ingredient:MP009-1
     property:   demo:strengthUnit
     bad value:  kg
     rule:       In
     message:    Strength unit must be one of: mg, g, microgram, mg/mL, IU.
6. pharmprod:MP10
     property:   idmp-mprd:hasDoseForm
     rule:       MinCount
     message:    A pharmaceutical product needs exactly one administrable dose form (e.g. tablet).
7. product:MP10
     property:   dct:identifier
     bad value:  MP10
     rule:       Pattern
     message:    A medicinal product needs exactly one ID that looks like MP001 (MP + 3 digits).
```

**Why 7 problems for 6 mistakes?** `five` breaks two rules: it isn't a decimal (`Datatype`), *and* it
can't be compared with 0 (`MinExclusive`). SHACL reports every broken rule separately.

Notice that each problem names the **exact node** and **property**, so you can trace it back to the CSV row.
The script also exits with code 1 on failure, so a pipeline (like the GitHub Actions workflow in this repo)
stops automatically when bad data comes in. Add `--full-report` to see pySHACL's original report.

## 3.5 (c) Query with SPARQL: [queries/medicines/](../queries/medicines/)

`scripts/query_medicines.py` loads **our data and the IDMP ontology into one graph** (14,840 triples),
then runs the 5 queries.

### Query 1: Count products

```
| numberOfProducts |
| 5                |
```

The ontology alone had 0 (Step 2, query 2). Data + ontology = 5.

### Query 2: Follow the relationships, product → substance, dose form, route

```sparql
?product a idmp-mprd:MedicinalProduct ; dct:identifier ?id ; rdfs:label ?name ;
         cmns-col:comprises ?pharmProduct .
?pharmProduct idmp-mprd:hasDoseForm/rdfs:label ?doseForm ;
              idmp-mprd:hasRouteOfAdministration/rdfs:label ?route .
?ingredient cmns-rlcmp:isManifestedIn ?pharmProduct ;
            cmns-rlcmp:isPlayedBy/rdfs:label ?substance ;
            demo:strengthValue ?strength ; demo:strengthUnit ?unit .
```

```
| id    | name                                  | substance                    | strength | unit  | doseForm              | route     |
| MP001 | Paraxample 500 mg tablets             | paracetamol                  | 500.0    | mg    | tablet                | oral use  |
| MP002 | Ibuxample 200 mg film-coated tablets  | ibuprofen                    | 200.0    | mg    | film-coated tablet    | oral use  |
| MP003 | Amoxample 250 mg/5 mL oral suspension | amoxicillin                  | 50.0     | mg/mL | oral suspension       | oral use  |
| MP004 | Metxample 850 mg tablets              | metformin hydrochloride      | 850.0    | mg    | tablet                | oral use  |
| MP005 | Nasxample 1 mg/mL nasal spray         | xylometazoline hydrochloride | 1.0      | mg/mL | nasal spray, solution | nasal use |
```

This walks the whole graph from 3.2, from the product to four different kinds of node, and rebuilds the
original table. `a/b` is a property path: follow `a`, then `b`.

### Query 3: Group and count by dose form

```
| doseForm              | numberOfProducts | products     |
| tablet                | 2                | MP001, MP004 |
| film-coated tablet    | 1                | MP002        |
| nasal spray, solution | 1                | MP005        |
| oral suspension       | 1                | MP003        |
```

### Query 4: Filter on values

*"Oral products with at least 500 mg of active substance"*:
`FILTER(?unit = "mg" && ?strength >= 500)`

```
| id    | name                      | substance               | strength | unit |
| MP004 | Metxample 850 mg tablets  | metformin hydrochloride | 850.0    | mg   |
| MP001 | Paraxample 500 mg tablets | paracetamol             | 500.0    | mg   |
```

Number comparisons work because strengths are stored as `xsd:decimal`, which is exactly what the SHACL
`sh:datatype` rule guarantees.

### Query 5: Why load the ontology next to the data?

*"How many ingredients are there?"* Our data only ever says `ActiveIngredient`:

```
| directMatches | viaClassHierarchy |
| 0             | 5                 |
```

- `?x a idmp-sub:Ingredient` finds **0**: no node is typed exactly `Ingredient`.
- `?x a/rdfs:subClassOf* idmp-sub:Ingredient` finds **5**: it follows the ontology's class hierarchy
  (`ActiveIngredient` → `Ingredient`).

That knowledge comes from IDMP-O. **This is the pay-off of mapping your data to a shared ontology:** your
queries can ask general questions ("all ingredients", "all substances") and get answers from specific data.

---

## 3.6 Exercises

1. **Add a sixth medicine** to `data/medicines.csv` (e.g. an "oral solution"), then re-run all three scripts.
   Does SHACL pass? Does it appear in every query?
2. **Break a rule on purpose:** change `MP002`'s unit to `mcg`. What does `validate.py` say? Fix it by
   adding `"mcg"` to the `sh:in` list in the shapes file.
3. **Write a query:** *"Which substances are hydrochloride salts?"* Hint:
   `FILTER(CONTAINS(?substance, "hydrochloride"))`.
4. **Add a shape:** require every route of administration to have exactly one label.
5. **Harder: a combination product.** Some medicines have two active substances. How would you change the
   CSV (one row per ingredient? a second column?) and `csv_to_rdf.py`? Ingredient IRIs already end in
   `-1`, so a second one can be `-2`.

## 3.7 Going further

- **Use the real strength model:** replace `demo:strengthValue` with `idmp-mprd:hasStrength` →
  `idmp-mprd:Strength` (look at the `Strength` class in Protégé first).
- **Use controlled vocabularies:** link dose forms and routes to EDQM Standard Terms codes, and substances to
  official identifiers, instead of making up IRIs.
- **Validate with the ontology:** pySHACL can load the ontology alongside the data
  (`validate(data, shacl_graph=shapes, ont_graph=ontology)`). SHACL's `sh:targetClass` follows
  `rdfs:subClassOf`, so a shape targeting `idmp-sub:Ingredient` then also checks every `ActiveIngredient`.
  (It's slower, about 25 seconds instead of 1, because the whole ontology is included.)
- **Use a real triple store:** load `medicines.ttl` and the ontology into GraphDB, Apache Jena Fuseki or
  another SPARQL server, and run the same `.rq` files there.

✅ **Done.** Next: [Step 4: put it on GitHub](04-publish-to-github.md).
