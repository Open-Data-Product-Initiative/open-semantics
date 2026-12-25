"""Match one sample payload field against a small local vocabulary."""

import argparse
import json

from .core import analyze_payload

VOCABULARY = {
    "wheat": "https://example.org/crops/wheat",
    "barley": "https://example.org/crops/barley",
}


def local_search(term, endpoint):
    uri = VOCABULARY.get(term.casefold())
    candidates = (
        [{"uri": uri, "evidence": [{"label": term, "graph": endpoint}]}] if uri else []
    )
    return {"candidates": candidates, "truncated": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("field", nargs="?", default="wheat")
    args = parser.parse_args()
    report = analyze_payload({args.field: 1}, "urn:example:crops", search=local_search)
    field = report["fields"][0]
    print(
        json.dumps(
            {
                "field": field["structural_path"],
                "candidate_uris": [c["uri"] for c in field["candidates"]],
            }
        )
    )


if __name__ == "__main__":
    main()
