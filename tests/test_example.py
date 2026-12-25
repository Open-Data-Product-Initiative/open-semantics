import json
import subprocess
import sys

import pytest


@pytest.mark.parametrize("name", ["wheat", "barley", "unknown"])
def test_customer_example_runs_from_an_empty_directory(name, tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "open_data_products_semantics.example", name],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
    )
    expected = [] if name == "unknown" else [f"https://example.org/crops/{name}"]
    assert json.loads(result.stdout) == {
        "field": f"/{name}",
        "candidate_uris": expected,
    }
