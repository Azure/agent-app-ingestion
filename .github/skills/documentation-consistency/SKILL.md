---
name: documentation-consistency
description: Keeps ingestion repository and published Agent Landing Zone documentation aligned with shipped formats, configuration, indexing, deployment, audit, and operator behavior.
---

# Ingestion documentation consistency

1. Identify the user, operator, developer, or cross-component behavior that changed.
2. Search this repository for the format, configuration key, index field,
   endpoint, job type, contract, and previous terminology.
3. Keep component READMEs limited to concise descriptions and central pointers.
   Keep internal engineering instructions, ADRs, schemas, contracts, governance,
   workflows, policies, and changelogs local.
4. Search `main` of
   [`Azure/AI-Landing-Zones`](https://github.com/Azure/AI-Landing-Zones/tree/main/docs/agent-landing-zone)
   for all affected application user, operator, and developer guides. Update
   every affected page in the coordinated change. Audit guidance belongs in
   [Monitoring & audit](https://azure.github.io/AI-Landing-Zones/agent-landing-zone/application-monitoring/),
   backed by executable local contracts, telemetry, and tests.
5. Register new published pages in that repository's `mkdocs.yml`.
6. Ensure examples match current defaults, App Configuration labels,
   supported deployment modes, and released component behavior.

When a documentation PR in `Azure/AI-Landing-Zones` describes behavior that
is not yet in a **Latest** release, add one line per required release to its
description, usually the Agent Landing Zone release that pins this component:
`Release: Azure/agent-landing-zone@vX.Y.Z`. The site's **Release gate** check
blocks the merge until each named repository's Latest release is that version
or later. Omit the line for improvements to documentation of behavior already
in Latest.

Publish application guides at
https://azure.github.io/AI-Landing-Zones/agent-landing-zone/ rather than
duplicating them locally. Report the central source commit or pull request and
publication status in the implementation handoff.
