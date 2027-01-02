"""Validate a serialized SDK mapping before it is attached to a payload profile."""
import json
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

from .assessment import require_format_checker

DATA = Path(__file__).with_name("data")
# Public, versioned copies of the schema files bundled with the plugin.
KB_SCHEMAS = (
    "https://raw.githubusercontent.com/Open-Data-Product-Initiative/odps-knowledge-base/"
    "e8cd0e92e4e3389fd7b78b39375e66bb851f3905/faq/semantics/"
)
SCHEMA_URIS = {
    "semantic-document.schema.json": (
        "https://raw.githubusercontent.com/Open-Data-Product-Initiative/open-semantics/"
        "v0.1.5/src/open_data_products_semantics/data/semantic-document.schema.json"
    ),
    "field-meanings.schema.json": KB_SCHEMAS + "field-meanings.schema.json",
    "sdk-payload-mappings.shacl.ttl": KB_SCHEMAS + "sdk-payload-mappings.shacl.ttl",
}
RDF_FORMATS = {
    "text/turtle": "turtle",
    "application/rdf+xml": "xml",
    "application/ld+json": "json-ld",
    "application/n-triples": "nt",
    "application/trig": "trig",
    "application/n-quads": "nquads",
}


def validate_annotation(text, media_type, *, compact=False):
    """Validate with the bundled rules and return their public URI."""
    if media_type in ("application/json", "application/yaml"):
        try:
            value = json.loads(text) if media_type == "application/json" else yaml.safe_load(text)
        except (ValueError, yaml.YAMLError) as exc:
            raise ValueError(f"Cannot parse the generated {media_type} annotation") from exc
        filename = "field-meanings.schema.json" if compact else "semantic-document.schema.json"
        schema = json.loads((DATA / filename).read_text(encoding="utf-8"))
        Draft202012Validator(schema, format_checker=require_format_checker()).validate(value)
        return SCHEMA_URIS[filename]

    from rdflib import Dataset, Graph
    from rdflib.graph import DATASET_DEFAULT_GRAPH_ID
    from pyshacl import validate

    kind = RDF_FORMATS[media_type]
    try:
        if kind in ("trig", "nquads"):
            dataset = Dataset()
            dataset.parse(data=text, format=kind)
            graph = dataset.graph(DATASET_DEFAULT_GRAPH_ID)
        else:
            graph = Graph().parse(data=text, format=kind)
    except Exception as exc:
        raise ValueError(f"Cannot parse the generated {media_type} annotation") from exc
    filename = "sdk-payload-mappings.shacl.ttl"
    shapes = Graph().parse(DATA / filename, format="turtle")
    if not validate(graph, shacl_graph=shapes)[0]:
        raise ValueError(f"Generated {media_type} annotation failed the SDK mapping shapes")
    return SCHEMA_URIS[filename]
