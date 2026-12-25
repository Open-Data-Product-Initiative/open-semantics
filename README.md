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

The SDK initializes a workspace SQLite database for the default vocabulary cache. The local teaching example requires no database initialization. The search command queries your configured vocabulary service. Results depend on its vocabulary and access policy. See the [usage guide](docs/usage.md) for connection profiles, optional SQLite storage, analysis, export and MCP.

## Use this repository as a vendor example

1. Inspect [the package definition](pyproject.toml). The installable distribution is `open-data-products-semantics`. Its `open_data_products.config_setup` entry point exposes the extension's connection setup to the SDK.
2. Install from source in a clean environment. Use a full commit ID in place of the default branch when recording evidence for a store listing.
3. Run `python -m pip install pytest` and `python -m pytest -q` after installing the tested SDK revision and extension. The tests exercise the installed package, SDK bridge and local example. The optional Professional integration tests skip when its distribution is absent.
4. A source listing can link to this repository, its license, a tested commit, a passing CI run and the two commands under **Try a field**. No vendor wheel upload is required.

## Package ownership

The implementation, schemas and tests were extracted from the public SDK at [a1bc0bb](https://github.com/Open-Data-Product-Initiative/odp-agent-sdk/tree/a1bc0bbaea4fe47d23722c152e6589eafc1b533e/plugins/semantics). This repository retains the Python package name, SDK setup entry point and [Apache 2.0 license](LICENSE). The SDK owns its optional command bridge. Professional Semantics is a separate commercial distribution that can add licensed scoring methods and LLM-assisted workflows. Source installation is available independently of a PyPI release.
