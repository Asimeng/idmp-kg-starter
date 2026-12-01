"""
Step 1 - Download the public IDMP Ontology (IDMP-O) v1.4.0.

Run from the project folder:

    python scripts/download_ontology.py

What it does
------------
1. Downloads the merged IDMP-O file from the official Pistoia Alliance GitHub
   repository. The URL points at a *fixed commit*, so the file never changes
   underneath you.
2. Checks the file's SHA-256 "fingerprint". If even one byte were different,
   the fingerprint would not match and the script stops with an error.
3. Saves it as  ontology/IdmpOntology-1.4.0.rdf

If the file is already there and correct, nothing is downloaded again.
"""

import hashlib
import sys
import urllib.request
from pathlib import Path

import helpers

REPO = "Pistoia-Alliance-Inc/Pistoia-Alliance-Ontologies"
COMMIT = "791c9a2b1cea56c9b234befaa584be3fd41c99a0"  # "Add the 1.4.0 consolidated version of IDMP-O", 2026-03-27
FILE_IN_REPO = "IDMP-O/1.4.0/IdentificationOfMedicinalProductsOntology.rdf"
URL = f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{FILE_IN_REPO}"
EXPECTED_SHA256 = "f1492bf151c1e3b8a7b6b468d09a42541e9f8d505c897328ebd49054caf22674"


def sha256_of(path: Path) -> str:
    """Compute the SHA-256 fingerprint of a file."""
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    target = helpers.ONTOLOGY_FILE
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.exists() and sha256_of(target) == EXPECTED_SHA256:
        print(f"Already downloaded and verified: {target}")
        return 0

    print(f"Downloading IDMP-O v1.4.0 from\n  {URL}")
    temp_file = target.with_suffix(".part")
    urllib.request.urlretrieve(URL, temp_file)

    actual = sha256_of(temp_file)
    if actual != EXPECTED_SHA256:
        temp_file.unlink()
        print("ERROR: the downloaded file does not have the expected SHA-256 fingerprint.")
        print(f"  expected {EXPECTED_SHA256}\n  got      {actual}")
        return 1

    temp_file.replace(target)
    size_mb = target.stat().st_size / 1_000_000
    print(f"Saved {size_mb:.1f} MB to {target}")
    print("SHA-256 fingerprint verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
