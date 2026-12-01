# Step 1: Explore IDMP-O in Protégé

**Goal:** open the IDMP Ontology in Protégé and get to know the four classes this project uses:
**medicinal product**, **ingredient**, **substance** and **dose form**.
**Time:** 30–45 minutes.
**You need:** the ontology file from [Step 0](00-setup.md) (`ontology/IdmpOntology-1.4.0.rdf`).

---

## 1.1 What is an ontology, in one minute?

An **ontology** is a shared, machine-readable dictionary for a field of knowledge. It defines:

- **Classes**: kinds of things (e.g. *medicinal product*, *substance*)
- **A class hierarchy**: *"every chemical substance is a substance"* (`ChemicalSubstance` **subClassOf** `Substance`)
- **Properties**: named relationships (e.g. `hasDoseForm`) and attributes
- **Restrictions**: rules about how classes relate (e.g. *"a pharmaceutical product has exactly 1 administrable dose form"*)

IDMP-O turns the ISO **IDMP** standards (ISO 11615, 11616, 11238, 11239, 11240), which regulators use to identify medicines, into an ontology (written in OWL, the Web Ontology Language). It's built by the
Pistoia Alliance with pharma companies, the EMA and the FDA.

**Protégé** is a free ontology editor from Stanford University. In this step we only *look*; we don't change anything.

## 1.2 Install Protégé

1. Go to the releases page: <https://github.com/protegeproject/protege-distribution/releases>
   (or the website <https://protege.stanford.edu/>).
2. Download the latest **stable 5.x** release for your system, e.g. `Protege-5.6.9-win.zip` (Windows),
   `...-mac.zip` (macOS) or `...-linux.tar.gz`.
   *Avoid versions marked "alpha" or "beta"; they can be unstable.*
3. Unzip it anywhere (e.g. `C:\Tools\Protege`). Java is included, so there's nothing else to install.
4. Start it:
   - **Windows:** double-click `Protege.exe` (or `run.bat`)
   - **macOS:** open `Protégé.app` (if macOS blocks it: right-click → *Open* → *Open*)
   - **Linux:** run `./run.sh`

> Can't install Protégé (e.g. on a locked-down work laptop)? Run
> `python scripts/inspect_key_classes.py` instead. It prints the same information as the Protégé panels
> described below. Its output is shown in [1.6](#16-check-your-findings-against-python).

## 1.3 Open the ontology

1. **File → Open...** and choose `ontology/IdmpOntology-1.4.0.rdf` from this project.
2. Wait. Loading can take up to a minute because IDMP-O **imports** 22 small ontologies from the OMG
   *Commons* library (`https://www.omg.org/spec/Commons/...`), which Protégé downloads from the internet.
   - If you're **offline**, Protégé will complain about *missing imports*. You can continue: all IDMP
     classes still load, but a few parent classes from Commons (like `FunctionalRole`) show up as bare names.
3. **Make it readable.** By default Protégé may show technical IDs. Switch to human-readable names with
   **View → Render by label (rdfs:label)**.

> Menu names can differ slightly between Protégé versions. If you can't find an item, look in the
> neighbouring menus or under **Window → Tabs / Views**.

## 1.4 Find your way around

The tabs along the top are different "views" of the same ontology. The ones you'll use are:

| Tab | What it shows |
|-----|---------------|
| **Active ontology** | Metadata: title, version (1.4.0), licence (MIT), contributors, imports |
| **Entities → Classes** (or the **Classes** tab) | Class hierarchy on the left; details of the selected class on the right |
| **Object properties** | Relationships between things, e.g. `hasDoseForm` |
| **Data properties** | Attributes with plain values (text, numbers, true/false) |

When you select a class, the right-hand side has two key panels:

- **Annotations**: human-readable information: `label`, `definition` (from SKOS), notes, the ISO source
- **Description**: the logic: **SubClass Of** (parents and restrictions), **Equivalent To**, **Instances**

**To find a class:** use the search box (magnifier icon, top right) or **Edit → Find...** (Ctrl+F / Cmd+F),
type e.g. `medicinal product`, and pick the class from the results.

## 1.5 Guided tour: the four key classes

For each class, find it, then fill in the questions. Answers are in [1.6](#16-check-your-findings-against-python).

### a) Medicinal product (`idmp-mprd:MedicinalProduct`)

The product as it is **authorised and sold**, e.g. "Paraxample 500 mg tablets".

- **Annotations → definition**: read it. Notice it's a *specification* (the description of a product), not a physical box on a shelf. IDMP-O keeps the specification (`MedicinalProduct`) separate from the physical thing (`PhysicalMedicinalProduct`).
- **Description → SubClass Of**: what is its named parent class?
- Find the restriction starting with **`comprises some ...`**. What two kinds of thing can a medicinal product be made of?
- Find **`isDescribedBy exactly 1 MedicinalProductHeaderRecord`**. *exactly 1* is a **cardinality** restriction.
- Look at **Instances**: it's empty. Remember this for Step 2.

### b) Ingredient (`idmp-sub:Ingredient`)

- **Definition** starts with *"role of a substance..."*. An ingredient isn't a kind of substance. It's a
  **role** a substance plays in a product. Paracetamol is a substance; *"paracetamol as the active ingredient
  of Paraxample"* is an ingredient.
- **SubClass Of**: the parent is `FunctionalRole`, which confirms the "role" idea.
- Expand the class hierarchy below Ingredient: you'll see `ActiveIngredient`, `InactiveIngredient`
  (with `Excipient`, `PreservativeIngredient`, ...) and `Adjuvant`.
- Find **`isManifestedIn max 1 PharmaceuticalProduct`** and the **`isPlayedBy`** restrictions.
  These are the links from an ingredient to its product and to its substance.

### c) Substance (`idmp-sub:Substance`)

- **Definition**: *"matter of defined composition..."*. This is the chemical or biological "stuff".
- Look at its many **subclasses**: `ChemicalSubstance`, `ProteinSubstance`, `NucleicAcidSubstance`,
  `PolymerSubstance`, `Mixture`... (ISO 11238 classifies substances in this way.)
- Restriction **`hasSubstanceName some SubstanceName`**: every substance has at least one name.

### d) Dose form (`idmp-mprd:PharmaceuticalDoseForm`)

*"The physical manifestation of a medicinal product"*: tablet, oral suspension, nasal spray...

- It has **three subclasses**. Which ones?
- Now select **PharmaceuticalProduct** and find its `hasDoseForm` restriction. Which of the three dose-form
  subclasses does it point to, and with which cardinality?

### e) (Optional) See it as a picture

**Window → Tabs → OntoGraf** (included with Protégé 5) draws classes as boxes and arrows.
Search for `MedicinalProduct` and double-click it to expand its neighbours.

### How the four fit together

This is what you just discovered, as a diagram. The mini-project in Step 3 builds data in exactly this shape.

```mermaid
flowchart TB
    MP["<b>Medicinal product</b><br/>e.g. Paraxample 500 mg tablets"]
    PP["<b>Pharmaceutical product</b><br/>what is administered"]
    DF["<b>Dose form</b> (administrable)<br/>e.g. tablet"]
    RT["<b>Route of administration</b><br/>e.g. oral use"]
    ING["<b>Ingredient</b> (a role)<br/>e.g. active ingredient, 500 mg"]
    SUB["<b>Substance</b><br/>e.g. paracetamol"]

    MP -- comprises --> PP
    PP -- hasDoseForm --> DF
    PP -- hasRouteOfAdministration --> RT
    ING -- isManifestedIn --> PP
    ING -- isPlayedBy --> SUB
```

## 1.6 Check your findings against Python

Run:

```bash
python scripts/inspect_key_classes.py
```

It prints, for each class, the same label, definition, parents, restrictions and subclasses as Protégé.
Abbreviated output:

```
CLASS       MedicinalProduct
label       medicinal product
definition  specification for a pharmaceutical product or combination of pharmaceutical products that
            may be administered to human beings (or animals) for treating or preventing disease, ...
SubClass Of (named parents): ProductSpecification
SubClass Of (restrictions) - 23 in total:
   - comprises some (ManufacturedItem or PharmaceuticalProduct)
   - hasDoseForm max 1 CombinedPharmaceuticalDoseForm
   - hasName some MedicinalProductName
   - isDescribedBy exactly 1 MedicinalProductHeaderRecord
   - isIdentifiedBy some MedicinalProductIdentifier
   ...

CLASS       Ingredient
definition  role of a substance that is specifically part of or used in the preparation of some
            manufactured item, pharmaceutical product, medication, or drug
SubClass Of (named parents): FunctionalRole
   - hasStrength min 0 Strength
   - isManifestedIn max 1 PharmaceuticalProduct
   - isManifestedIn min 0 ManufacturedItem
   - isPlayedBy min 0 (isIncludedIn min 0 ManufacturedItem)
   - isPlayedBy min 0 (isIncludedIn min 0 PharmaceuticalProduct)
Direct subclasses: ActiveIngredient, Adjuvant, InactiveIngredient

CLASS       Substance
SubClass Of (named parents): ProductSpecification, Specification
   - hasSubstanceName some SubstanceName
   - isIdentifiedBy some (SubstanceCode or SubstanceIdentifier)
   ...
Direct subclasses: Acid, Base, Ester, Hydrate, PolydisperseSubstance, PolymerStartingMaterial, Salt,
                   SingleSubstance, SpecifiedSubstance

CLASS       PharmaceuticalDoseForm
SubClass Of (named parents): Specification
Direct subclasses: AdministrableDoseForm, CombinedPharmaceuticalDoseForm, ManufacturedDoseForm
```

**Answers to the questions above:**

| Question | Answer |
|----------|--------|
| Parent of MedicinalProduct | `ProductSpecification` |
| A medicinal product *comprises*... | a `ManufacturedItem` or a `PharmaceuticalProduct` |
| Instances of MedicinalProduct | none: the ontology is a schema, not a database |
| Parent of Ingredient | `FunctionalRole` (an ingredient is a role) |
| Subclasses of PharmaceuticalDoseForm | `AdministrableDoseForm`, `CombinedPharmaceuticalDoseForm`, `ManufacturedDoseForm` |
| PharmaceuticalProduct's dose form | `hasDoseForm exactly 1 AdministrableDoseForm` |

### Reading restriction syntax

Protégé uses **Manchester syntax**. Read it as plain English:

| Restriction | Means |
|-------------|-------|
| `hasName some MedicinalProductName` | has **at least one** name |
| `hasDoseForm exactly 1 AdministrableDoseForm` | has **exactly one** dose form, and it is administrable |
| `hasDoseForm max 1 CombinedPharmaceuticalDoseForm` | has **at most one** combined dose form (zero is fine) |
| `hasContraindication min 0 Contraindication` | **may** have contraindications (documents that the link exists, but nothing is required) |
| `isRelatedSubstanceTo only Substance` | **if** it has related substances, they must all be substances |

✅ **Done.** Next: [Step 2: query the ontology with SPARQL](02-sparql-on-the-ontology.md).
