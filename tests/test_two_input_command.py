"""The Open command accepts two files and never requires stdin."""

import json
from pathlib import Path
import subprocess
import sys

import pytest
import yaml

from open_data_products_semantics import cli
from open_data_products_semantics.__main__ import main


def test_two_files_annotate_product(tmp_path, monkeypatch, capsys):
    product = tmp_path / "airport product.yaml"
    original = (Path(__file__).parent / "fixtures/odps_v43_profiles.yaml").read_bytes()
    product.write_bytes(original)
    payload = tmp_path / "payload.json"
    payload.write_text('{"wheat": 45}')
    monkeypatch.setenv("OPEN_SEMANTICS_VOCABULARY_URL", "https://vocab.example")

    def lookup(term, endpoint):
        assert (term, endpoint) == ("wheat", "https://vocab.example")
        return {
            "candidates": [
                {
                    "uri": "urn:wheat",
                    "evidence": [{"label": "wheat", "match_type": "exact"}],
                }
            ]
        }

    monkeypatch.setattr(cli, "search_concepts", lookup)
    argv = ["--product", str(product), "--payload", str(payload)]
    assert main(argv) == 0
    report = tmp_path / "airport product.assessment.json"
    assert json.loads(capsys.readouterr().out) == json.loads(report.read_text())
    enriched = yaml.safe_load((tmp_path / "airport product.annotated.yaml").read_text())
    default = enriched["product"]["semantics"]["payloads"]["default"]
    assert (
        json.loads(default["artifact"]["spec"])["mappings"][0]["concept_uri"]
        == "urn:wheat"
    )
    assert product.read_bytes() == original
    assert (tmp_path / "airport product.assessment.semantics.json").is_file()
    previous = report.read_bytes()
    assert main(argv) != 0
    assert report.read_bytes() == previous


@pytest.mark.parametrize("extra", [[], ["--source-dir", "docs"], ["--llm"]])
def test_missing_inputs_and_professional_options_fail_without_stdin(extra):
    argv = ["--product", "product.yaml"]
    if extra:
        argv += ["--payload", "payload.json", *extra]
    result = subprocess.run(
        [sys.executable, "-m", "open_data_products_semantics", *argv],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert result.returncode == 2
    assert (
        "unrecognized arguments" in result.stderr
        if extra
        else "--payload" in result.stderr
    )


def test_public_document_api_requires_professional_before_reading(
    tmp_path, monkeypatch
):
    from open_data_products_semantics import build_context, core

    def unavailable(**kwargs):
        raise ValueError("Professional Semantics is required")

    monkeypatch.setattr(core, "_professional_workflow", unavailable)
    with pytest.raises(ValueError, match="Professional Semantics"):
        build_context(
            tmp_path / "missing", lambda *_: pytest.fail("model called"), "model"
        )


def test_two_files_use_workspace_cache(tmp_path, monkeypatch):
    workspace_api = pytest.importorskip("open_data_products.plugins")
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("OPEN_SEMANTICS_VOCABULARY_URL", raising=False)
    (tmp_path / "connections.yaml").write_text(
        f"version: 1\nstorage:\n  path: {tmp_path / 'storage' / 'cache.sqlite3'}\n  journal_mode: delete\n"
        "connections:\n  semantics:\n    platform: semantics\n"
        "    base_url: https://vocab.example\n"
    )
    workspace_api.open_workspace(
        tmp_path, connections_file=tmp_path / "connections.yaml"
    ).storage.initialize()
    original = yaml.safe_load(
        (Path(__file__).parent / "fixtures/odps_v43_profiles.yaml").read_text()
    )
    payload = tmp_path / "payload.json"
    payload.write_text('{"wheat": 1}')

    def lookup(term, endpoint, **kwargs):
        return {"candidates": [], "truncated": False}

    monkeypatch.setattr(cli, "search_concepts", lookup)
    for name in ["first", "second"]:
        product = tmp_path / (name + ".json")
        product.write_text(json.dumps(original))
        assert main(["--product", str(product), "--payload", str(payload)]) == 0
        assert product.with_suffix(".annotated.json").is_file()
        monkeypatch.setattr(
            cli, "search_concepts", lambda *a, **kw: pytest.fail("cache miss")
        )
