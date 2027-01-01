# Open Semantics

Open Semantics is the open-source vocabulary extension for the [Open Data Products SDK](https://github.com/Open-Data-Product-Initiative/odp-agent-sdk). It finds candidate concepts for JSON fields, supports exact and normalized Levenshtein matching, and exports reviewed mappings. A label match is evidence for a candidate. The application or reviewer decides whether the concept fits the field.

## Annotate your product

With Python 3.12+ and a configured vocabulary, an agent can pass two files:

```sh
python -m open_data_products_semantics --product product.yaml --payload sample.json
```

The command writes an annotated copy beside the product and prints its JSON
assessment. See the [automation guide](docs/usage.md#annotate-a-product-from-an-agent-or-pipeline)
for one-time vocabulary configuration, output files and exit statuses.
Supporting documents and use cases are features of Professional Semantics.

## Try a field

With Python 3.12 or newer, install Open Semantics and run the local example:

```sh
python -m pip install open-data-products-semantics
python -m open_data_products_semantics.example wheat
```

Expected output:

```json
{"field": "/wheat", "candidate_uris": ["https://example.org/crops/wheat"]}
```

Try `barley` for a second match or `unknown` for an empty candidate list. The example calls the extension's payload analyzer with a two-term teaching vocabulary. It runs locally after installation. The example.org identifiers belong to the sample.

## Connect a vocabulary

For the full SDK command workflow, the integration tests use SDK revision `0fdee7e5fe307248a2114b9d0d8c6e7d34f0022a`. Install that revision and the extension together in a fresh environment. From this repository's root:

```sh
python -m pip install "open-data-products @ git+https://github.com/Open-Data-Product-Initiative/odp-agent-sdk.git@0fdee7e5fe307248a2114b9d0d8c6e7d34f0022a" .
open-data-products storage init --workspace . --journal-mode delete
open-data-products semantics config setup --cache-workspace .
open-data-products semantics search --term wheat --json
```

With the Open Data Products SDK, Open Semantics uses the workspace SQLite database to cache vocabulary lookups. Reusing fresh results for recurring field names can speed up batch processing and reduce vocabulary-service requests. The local teaching example requires no database initialization. The search command queries your configured vocabulary service. Results depend on its vocabulary and access policy. See the [usage guide](docs/usage.md) for connection profiles, optional SQLite storage, analysis, export and MCP.

## Use this repository as a vendor example

1. Inspect [the package definition](pyproject.toml). The installable distribution is `open-data-products-semantics`. Its `open_data_products.config_setup` entry point exposes the extension's connection setup to the SDK.
2. Install from source in a clean environment. Use a full commit ID in place of the default branch when recording evidence for a store listing.
3. Run `python -m pip install pytest` and `python -m pytest -q` after installing the tested SDK revision and extension. The tests exercise the installed package, SDK bridge and local example. The optional Professional integration tests skip when its distribution is absent.
4. A source listing can link to this repository, its license, a tested commit, a passing CI run and the two commands under **Try a field**. No vendor wheel upload is required.

## Package ownership

The implementation, schemas and tests were extracted from the public SDK at [a1bc0bb](https://github.com/Open-Data-Product-Initiative/odp-agent-sdk/tree/a1bc0bbaea4fe47d23722c152e6589eafc1b533e/plugins/semantics). This repository retains the Python package name, SDK setup entry point and [Apache 2.0 license](LICENSE). The SDK owns its optional command bridge. Professional Semantics is a separate commercial distribution that can add licensed scoring methods and LLM-assisted workflows. Source installation is available independently of a PyPI release.

## Assistant skills

Choose a skill for the job. Each folder includes instructions for Codex and Claude Code.

- [Annotate a product from a sample](skills/open-semantics-annotate-product/SKILL.md) — Generate an annotated ODPS product and field assessment in one unattended two-file run.
- [Explain semantic assessment coverage](skills/open-semantics-audit-coverage/SKILL.md) — Explain which fields were mapped, left unresolved or never searched in an existing Open Semantics assessment.
- [Export a field dictionary](skills/open-semantics-export-dictionary/SKILL.md) — Turn an assessment into a reader-facing JSON dictionary of field meanings and vocabulary links.
- [Export semantic mappings as RDF](skills/open-semantics-export-rdf/SKILL.md) — Serialize a payload mapping as Turtle and deliver an ODPS snippet with a relative reference.
- [Find vocabulary concepts for a term](skills/open-semantics-find-concepts/SKILL.md) — Look up a field name and inspect the vocabulary labels, URIs and lexical evidence returned for it.
- [Map fields in a JSON sample](skills/open-semantics-map-payload/SKILL.md) — Assess observed payload fields against a vocabulary without requiring an ODPS product.
- [Apply explicit mapping decisions](skills/open-semantics-review-mappings/SKILL.md) — Produce a reviewed mapping artifact from a saved assessment and the reviewer’s field-by-field decisions.
- [Set up Open Semantics](skills/open-semantics-setup/SKILL.md) — Verify the local analyzer, then configure and test the vocabulary connection needed for a real payload.

From an installation built from this revision, copy the chosen folder from `$VIRTUAL_ENV/share/open-data-products/open-data-products-semantics/skills/` into the project’s `.agents/skills/` for Codex or `.claude/skills/` for Claude Code. Copy the whole folder so the examples and release history travel with it.

With the wheel installed in an active virtual environment, copy a
skill into the project where you use your agent. For Codex:

```sh
mkdir -p .agents/skills
cp -R "$VIRTUAL_ENV/share/open-data-products/open-data-products-semantics/skills/open-semantics-setup" .agents/skills/
```

For Claude Code, use `.claude/skills/` as the destination. Start a new agent
session in the project and ask it to use `open-semantics-setup` to run the
local wheat example and report the field path and candidate URI.
