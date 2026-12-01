# Glossary

Short, plain-language definitions of the terms used in this project.

| Term | Meaning |
|------|---------|
| **ABox / TBox** | *TBox* ("terminology") = the schema: classes, properties, rules (the ontology). *ABox* ("assertions") = the data about actual things (our 5 medicines). |
| **Class** | A kind of thing, e.g. `MedicinalProduct`. Things that belong to a class are its *instances*. |
| **Cardinality** | How many: `exactly 1`, `min 0`, `max 1`, `some` (= at least 1). |
| **CSV** | Comma-separated values: a plain-text table, e.g. exported from Excel. |
| **Dose form** | The physical form of a medicine: tablet, oral suspension, nasal spray... IDMP separates *manufactured* (what the factory makes), *administrable* (what the patient takes) and *combined* dose forms. |
| **Graph** | A network of nodes (things) connected by edges (relationships). In RDF, a set of triples. |
| **IDMP** | *Identification of Medicinal Products*: a family of ISO standards (11615, 11616, 11238, 11239, 11240) that regulators such as EMA and FDA use to describe medicines consistently. |
| **IDMP-O** | The IDMP Ontology: the IDMP standards expressed in OWL, published by the Pistoia Alliance. |
| **Individual / instance** | One specific thing, e.g. `product:MP001`. |
| **Inference / reasoning** | Deriving new facts from rules, e.g. "MP001-1 is an ActiveIngredient, ActiveIngredient is a subclass of Ingredient, so MP001-1 is an Ingredient". |
| **Ingredient** | In IDMP-O, a **role** that a substance plays in a product (active, excipient, adjuvant...), not the substance itself. |
| **IRI** | Internationalized Resource Identifier: the globally unique name of a thing in RDF; looks like a URL. |
| **Knowledge graph** | Data stored as a graph *plus* the meaning of its terms (an ontology), so machines can integrate and reason over it. |
| **Literal** | A plain value in RDF: text (`"paracetamol"`), a number (`500.0`), a date... Literals can have a datatype (`xsd:decimal`) or a language tag (`@en-GB`). |
| **Manchester syntax** | The readable notation Protégé uses for OWL rules, e.g. `hasDoseForm exactly 1 AdministrableDoseForm`. |
| **Medicinal product** | The product as authorised for sale (name, authorisation, packages); *comprises* one or more pharmaceutical products / manufactured items. |
| **Namespace / prefix** | A common IRI beginning plus its nickname, e.g. `idmp-mprd:` = `https://spec.pistoiaalliance.org/idmp/ontology/ISO/ISO11615-MedicinalProducts/`. |
| **Ontology** | A formal, shared vocabulary for a domain: classes, properties and rules. |
| **Open vs closed world** | OWL assumes missing facts are *unknown* (open world); SHACL treats missing facts as *absent* (closed world). |
| **OWL** | Web Ontology Language (W3C standard) for writing ontologies. |
| **Pharmaceutical product** | What is actually administered to the patient: an active ingredient in an administrable dose form via a route. |
| **Property** | A named relationship. *Object property* links two things (`hasDoseForm`); *data property* links a thing to a literal value (`strengthValue`). |
| **Property path** | SPARQL shortcut to follow several links: `a/b` (a then b), `a|b` (a or b), `a*` (zero or more), `a+` (one or more), `^a` (backwards). |
| **Protégé** | Free ontology editor from Stanford University. |
| **RDF** | Resource Description Framework: the W3C data model where everything is a triple. |
| **RDF/XML, Turtle** | Two file formats for RDF. IDMP-O is published as RDF/XML (`.rdf`); our output is Turtle (`.ttl`), which is easier to read. |
| **rdflib** | Python library for reading, writing and querying RDF. |
| **Restriction** | An OWL rule attached to a class, e.g. "every PharmaceuticalProduct hasDoseForm exactly 1 AdministrableDoseForm". |
| **SHACL** | Shapes Constraint Language (W3C standard) for **validating** RDF data against rules. |
| **Shape** | A set of SHACL rules for one kind of node (*NodeShape*) or one property (*PropertyShape*). |
| **SKOS** | A W3C vocabulary for labels and definitions; IDMP-O uses `skos:definition`. |
| **SPARQL** | The query language for RDF graphs (like SQL for tables). |
| **Subclass** | A more specific class: `ChemicalSubstance` **subClassOf** `Substance` means every chemical substance is a substance. |
| **Substance** | The matter itself (paracetamol, ibuprofen...), described by ISO 11238. |
| **Triple** | One RDF statement: *subject – predicate – object*, e.g. `product:MP001 – rdfs:label – "Paraxample 500 mg tablets"`. |
| **pySHACL** | Python library that checks RDF data against SHACL shapes. |
| **Virtual environment (.venv)** | A private folder of Python packages for one project. |
