# pytest loads this file automatically before running the tests.
# It lets the tests do `import helpers`, `import csv_to_rdf`, ... from the scripts/ folder.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
