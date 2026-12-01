# Step 0: Set up your computer

**Goal:** have Python, the project's libraries and the IDMP ontology ready to go.
**Time:** about 15 minutes.

---

## 0.1 Install the tools

| Tool | What it's for | Get it |
|------|---------------|--------|
| **Python 3.10 or newer** | runs the scripts | <https://www.python.org/downloads/>. On Windows, tick **"Add python.exe to PATH"** in the installer. |
| **Git** | version control, pushing to GitHub | <https://git-scm.com/downloads> |
| **A code editor** (recommended: VS Code) | reading and editing files | <https://code.visualstudio.com/> |
| **Protégé Desktop** | looking at the ontology (step 1) | covered in [01-explore-in-protege.md](01-explore-in-protege.md) |

Check that Python and Git work. Open a terminal (Windows: *PowerShell*; macOS: *Terminal*) and type:

```bash
python --version     # should print Python 3.10 or higher
git --version
```

> **Windows tip:** if `python` isn't found, try `py --version` and use `py` instead of `python` everywhere below.
> **macOS/Linux tip:** you may need `python3` instead of `python`.

## 0.2 Get the project

If you're starting from the GitHub repository:

```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
```

(If you already have the folder on your computer, just `cd` into it.)

## 0.3 Create a virtual environment

A **virtual environment** (`.venv`) is a private box of Python packages just for this project,
so it can't clash with other projects on your computer.

```bash
python -m venv .venv
```

Now **activate** it. You need to do this every time you open a new terminal:

| System | Command |
|--------|---------|
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |
| Windows Command Prompt | `.venv\Scripts\activate.bat` |
| Windows Git Bash | `source .venv/Scripts/activate` |
| macOS / Linux | `source .venv/bin/activate` |

Your prompt now starts with `(.venv)`. That's how you know it worked.

> **PowerShell says "running scripts is disabled on this system"?** Run this once, then try again:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## 0.4 Install the Python libraries

```bash
python -m pip install -r requirements.txt
```

This installs:

- **rdflib**: reads and writes RDF files and runs SPARQL queries in Python
- **pyshacl**: checks RDF data against SHACL rules
- **pytest**: runs the automated checks in `tests/`

## 0.5 Download the IDMP ontology

```bash
python scripts/download_ontology.py
```

Expected output:

```
Downloading IDMP-O v1.4.0 from
  https://raw.githubusercontent.com/Pistoia-Alliance-Inc/Pistoia-Alliance-Ontologies/791c9a2.../IDMP-O/1.4.0/IdentificationOfMedicinalProductsOntology.rdf
Saved 1.5 MB to ...\ontology\IdmpOntology-1.4.0.rdf
SHA-256 fingerprint verified.
```

### Where does the file come from?

The Pistoia Alliance publishes IDMP-O on GitHub at
<https://github.com/Pistoia-Alliance-Inc/Pistoia-Alliance-Ontologies> in the `IDMP-O/` folder.
Each version (1.2.0, 1.3.0, 1.4.0) is **one merged file** in RDF/XML format.
Version 1.4.0 is the newest *public* release. Newer versions go to Pistoia Alliance members first.

The script downloads the file from a **fixed commit**, not "whatever is on `main` today", and
checks its **SHA-256 fingerprint**. That way everyone who runs this project gets exactly the same
file, and the expected outputs in these guides stay correct.

> **Prefer clicking?** Open the GitHub link above → `IDMP-O` → `1.4.0` →
> `IdentificationOfMedicinalProductsOntology.rdf` → **Download raw file**, and save it as
> `ontology/IdmpOntology-1.4.0.rdf`.

## 0.6 Check everything works

```bash
python -m pytest
```

You should see `9 passed`. If any tests are *skipped*, the ontology isn't downloaded yet (repeat 0.5).

✅ **Done.** Next: [Step 1: explore the ontology in Protégé](01-explore-in-protege.md).
