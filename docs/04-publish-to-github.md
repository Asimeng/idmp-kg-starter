# Step 4: Put the project on GitHub

**Goal:** publish this project as a public (or private) GitHub repository, so others can see it and
GitHub Actions can run the pipeline automatically on every push.
**Time:** 10–15 minutes.

---

## 4.1 What gets uploaded (and what doesn't)

The [.gitignore](../.gitignore) file tells Git what to **leave out**:

| Left out | Why |
|---|---|
| `.venv/` | your personal Python installation; others create their own from `requirements.txt` |
| `ontology/*.rdf` | the IDMP-O file belongs to the Pistoia Alliance; anyone can re-download it with `download_ontology.py` |
| `output/` | generated files; anyone can regenerate them by running the scripts |

Everything else (scripts, queries, shapes, CSVs, docs, tests) is uploaded.

## 4.2 Make a local Git repository (skip if `git status` already works)

In the project folder:

```bash
git init -b main
git add .
git status            # check the list: no .venv, no .rdf, no output/
git commit -m "IDMP-O starter: Protégé tour, SPARQL with rdflib, CSV->RDF->SHACL mini-project"
```

> First time using Git? Tell it who you are (once per computer):
> `git config --global user.name "Your Name"` and `git config --global user.email "you@example.com"`.

## 4.3 Create the repository on GitHub

**Option A: in the browser (easiest)**

1. Sign in at <https://github.com> → **+** (top right) → **New repository**.
2. Name it, e.g. `idmp-kg-starter`. Choose Public or Private.
3. **Do not** tick "Add a README", ".gitignore" or "license". The project already has them, and they would cause
   a conflict on the first push.
4. Click **Create repository**. GitHub then shows the commands for "...push an existing repository". They are:

```bash
git remote add origin https://github.com/<your-username>/idmp-kg-starter.git
git push -u origin main
```

**Option B: with the GitHub CLI (`gh`)**

```bash
gh auth login                                   # once
gh repo create idmp-kg-starter --public --source . --push
```

## 4.4 Check it worked

1. Open your repository page. The README is shown, with its diagram rendered.
2. Click the **Actions** tab. A workflow called **tests** starts automatically
   ([.github/workflows/tests.yml](../.github/workflows/tests.yml)). It installs Python, downloads the
   ontology, runs every step and the tests. After 1–2 minutes you should see a green tick ✅.
3. **Optional status badge:** add this line under the title in `README.md` (replace the placeholders),
   then commit and push:

   ```markdown
   ![tests](https://github.com/<your-username>/idmp-kg-starter/actions/workflows/tests.yml/badge.svg)
   ```

## 4.5 Everyday Git cycle from now on

```bash
git status                    # what changed?
git add <files>               # choose what to save
git commit -m "Explain what and why"
git push                      # upload to GitHub
```

## 4.6 Nice finishing touches

- **Licence for your own code:** GitHub → *Add file → Create new file* → name it `LICENSE` → *Choose a license
  template* (MIT is common for small projects). The IDMP-O ontology keeps its own MIT licence.
- **Topics:** on the repo page, click ⚙ next to *About* and add topics like `knowledge-graph`, `rdf`, `sparql`,
  `shacl`, `ontology`, `idmp`, `pharma`.
