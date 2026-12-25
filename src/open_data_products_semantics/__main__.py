"""Annotate an ODPS product from one payload sample without prompting."""

import argparse
import os
from pathlib import Path
from urllib.parse import urlsplit

from .cli import run


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--product", required=True, type=Path, help="ODPS 4.3 product")
    parser.add_argument(
        "--payload", required=True, type=Path, help="JSON payload sample"
    )
    parser.set_defaults(
        semantics_action="analyze",
        placement="inline",
        format="application/json",
        json=True,
        llm=False,
        context=None,
        derived_context=None,
        artifact=None,
        match_method="normalized-levenshtein",
        language="en",
        config="connections.yaml",
        connection=None,
    )
    args = parser.parse_args(argv)
    for path in (args.product, args.payload):
        if not path.is_file():
            parser.error(f"Input must be a file: {path}")
    product = args.product.resolve()
    args.input = args.payload
    args.odps_output = product.with_name(product.stem + ".annotated" + product.suffix)
    args.output = product.with_name(product.stem + ".assessment.json")
    endpoint = os.environ.get("OPEN_SEMANTICS_VOCABULARY_URL")
    if endpoint is not None:
        try:
            parts = urlsplit(endpoint)
            _ = parts.port
        except ValueError:
            parser.error("Invalid OPEN_SEMANTICS_VOCABULARY_URL")
        if (
            parts.scheme != "https"
            or not parts.hostname
            or parts.username is not None
            or parts.password is not None
            or parts.query
            or parts.fragment
            or any(char.isspace() or ord(char) < 32 for char in endpoint)
        ):
            parser.error("OPEN_SEMANTICS_VOCABULARY_URL must be an HTTPS base URL")
        return run(args, endpoint=endpoint.rstrip("/"))
    try:
        import open_data_products.plugins
    except ModuleNotFoundError as exc:
        if exc.name != "open_data_products.plugins":
            raise
        parser.error(
            "Set OPEN_SEMANTICS_VOCABULARY_URL to your HTTPS vocabulary API, "
            "or install the SDK with workspace connection support."
        )
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
