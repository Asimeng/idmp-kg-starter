# ontology/

This folder holds the **IDMP Ontology (IDMP-O) v1.4.0** after you download it:

```bash
python scripts/download_ontology.py
```

The file (`IdmpOntology-1.4.0.rdf`, about 1.5 MB, RDF/XML format) is **not committed** to Git.
The download script fetches it from the official Pistoia Alliance repository at a fixed
commit and checks its SHA-256 fingerprint, so everyone gets exactly the same file.

- Source: <https://github.com/Pistoia-Alliance-Inc/Pistoia-Alliance-Ontologies/tree/main/IDMP-O/1.4.0>
- Licence: MIT (stated inside the ontology file, in the `dct:license` / `dct:rights` annotations)
- Copyright: EDM Council, Inc. and Pistoia Alliance, Inc.
