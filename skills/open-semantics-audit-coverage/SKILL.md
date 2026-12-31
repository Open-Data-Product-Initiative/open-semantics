---
name: open-semantics-audit-coverage
description: Explain which fields were mapped, left unresolved or never searched in an existing Open Semantics assessment.
license: Apache-2.0
metadata:
  version: 0.1.0
  odps-display-name: Explain semantic assessment coverage
  odps-status: experimental
  odps-kind: skill
  odps-scope: sdk
  odps-source-type: external
  odps-release-history: RELEASE-HISTORY.md
  odps-domains: '[]'
  odps-license: '"Apache-2.0"'
  odps-owner: '"Open Data Product Initiative"'
  odps-creators: '[]'
  odps-maintainers: '[]'
  odps-sdk: '{"package":"open-data-products","version_scheme":"pep440","constraint":">=0.9.0","evidence":null}'
  odps-plugins: '[{"id":"open-data-products-semantics","store_plugin_id":"open-data-products-semantics","required":true,"license_class":"open","installation_url":"https://github.com/Open-Data-Product-Initiative/open-semantics","details_url":"https://plugins.maysano.com/plugins/open-data-products-semantics/"}]'
  odps-dependencies: '[]'
  odps-environments: '{"claude-code":{"evidence":null,"status":"untested","tested_versions":null},"codex":{"evidence":null,"status":"untested","tested_versions":null}}'
  odps-effects: '["read"]'
  odps-execution-paths: '["cli"]'
  odps-workflow-paths: '[]'
  odps-resources: '[]'
  odps-catalog-url: https://raw.githubusercontent.com/Maysano/Professional-skills-and-workflows/main/catalog/index.json
---

# Explain semantic assessment coverage

## Goal

Explain which fields were mapped, left unresolved or never searched in an existing Open Semantics assessment.

## Inputs

Assessment JSON and the detailed JSON semantic artifact it references.

## Checks for Claude and Codex

**NOTE — Required: keep this section and mandatory Claude and Codex guidance:** Keep this shared guidance unchanged in every skill and workflow. Add task-specific checks after this block.

Before starting, use your normal shell to check task inputs, the output location, and required SDK and plugins. If a required SDK or plugin is missing, explain its purpose and use the verified installation instructions in this skill with the user's authorization, then recheck it and resume the original task. If installation or compatibility is unknown, stop only the affected steps and report the blocker. Do not ask for or expose credentials.

For each required commercial plugin, check whether the user already has a valid license through the documented local check or existing account. If access is missing, explain which capability requires it and suggest checking with their organization’s license administrator. Never request license secrets. Optional plugins do not block unrelated tasks. For a declared Maysano plugin, match its `store_plugin_id` exactly in https://plugins.maysano.com/api/plugin-index. For setup or access information, use only the matching `codex_info_url` from the index. If the index, ID or information URL is unavailable, report that the information link is unavailable and continue any supported local work. Do not guess a link. A listing does not establish compatibility or entitlement.

If the user wants to buy a required commercial license, show the verified `details_url` for that exact plugin in the Maysano store. Let the user complete the purchase there. Never submit an order or request payment details.

### Task-specific checks

Use the project’s Python 3.12 environment. Check `python -m open_data_products_semantics.example wheat` first. If a dependency is missing, install it with permission:

```sh
python -m pip install "open-data-products @ git+https://github.com/Open-Data-Product-Initiative/odp-agent-sdk.git@0fdee7e5fe307248a2114b9d0d8c6e7d34f0022a" "open-data-products-semantics @ git+https://github.com/Open-Data-Product-Initiative/open-semantics.git@629efcc548ec58ca9c2cdaabcd1f03b24946a9bc"
```

Recheck `open-data-products --version`, `python -m pip check`, and `python -m open_data_products_semantics.example wheat` in the same environment before resuming.

For setup diagnostics see [open-semantics-setup](https://github.com/Open-Data-Product-Initiative/open-semantics/tree/main/skills/open-semantics-setup).

## Steps

Read fields and process.phases in the assessment. Join phase fieldResults to fields by path. Read metrics.mappingCoverage and metrics.acceptedCoverage with their recorded denominators. Inspect the companion mappings for proposed versus accepted decisions.

## Decisions and review

A missing ratio or incomplete search cannot establish zero coverage. Count observed paths once across phases. Keep service failures and completed no-match outcomes separate.

## Output

Return counts, denominators and the affected paths with a reason for each unresolved or incomplete group.

## Example

If one observed field has a proposal and another lookup failed, report the failed path separately and use the recorded coverage denominator.
