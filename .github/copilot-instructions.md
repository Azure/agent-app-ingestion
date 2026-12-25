# Repository development and release instructions

Read `AGENTS.md` and every scoped instruction that applies to changed files.
Executable configuration and current implementation take precedence over
examples in prose.

## Issue references in Copilot-created pull requests

- Write pull request titles and descriptions in English.
- When creating or updating a pull request for work associated with existing
  issues, include a dedicated `Refs` line in the pull request description.
  Use `Refs #123` for an issue in the same repository and
  `Refs Azure/agent-landing-zone#123` for a central issue from a component
  repository. Use a separate line for each issue.
- Verify the issue exists and is actually addressed by the pull request.
  Preserve valid existing references when editing the description. A mention
  only in a comment, commit message or title does not replace the `Refs` line.
- Use `Refs`, not automatic closing keywords such as `Fixes`, `Closes` or
  `Resolves`. Board sync handles completion after validated release delivery.
- If no issue is associated with the work, do not invent one, require its
  creation or add an `Issue: none` declaration. Do not copy unrelated issue
  references from another pull request.
- Before submitting or handing off a pull request, read back its description
  and confirm the applicable references are present. This is agent guidance,
  not a merge-blocking requirement for external contributors.

## Branching

This repository uses:

- `develop` for ongoing development;
- `main` for stable released versions.

Unless a maintainer explicitly authorizes an exception:

1. Start implementation work from `develop`.
2. Use `feature/<short-description>` for feature branches.
3. Target feature pull requests to `develop`, never `main`.
4. Use `release/x.y.z` branches created from `develop`.
5. Target release pull requests to `main`.

Do not mix new feature work into release branches. A maintainer-authorized
one-off branch or pull-request target exception applies only to that task and
does not change repository policy.

Dependabot security-update PRs are generated against the default branch even
when version updates target `develop`. The release guard allows only
same-repository PRs authored by `dependabot[bot]` with a `dependabot/*` head
branch to target `main`. All required checks still apply.

Use clear conventional commit subjects such as:

- `feat: add document format support`
- `fix: preserve index authorization metadata`
- `docs: document ingestion configuration`
- `chore: prepare release 2.6.0`

## Versioning

Follow semantic versioning:

- PATCH: compatible bug fixes and small compatible improvements.
- MINOR: backward-compatible features.
- MAJOR: breaking changes.

For release `2.6.0`, keep these forms aligned:

| Surface | Value |
| --- | --- |
| Branch | `release/2.6.0` |
| Root `VERSION` | `2.6.0` |
| Changelog heading | `## [v2.6.0] - YYYY-MM-DD` |
| Git tag and GitHub Release title | `v2.6.0` |

Never add `v` to `VERSION` or a release branch name. Feature work must not
preemptively change `VERSION`.

The GitHub Release title must be exactly the tag, with no product or service
prefix: use `v2.6.0`, never `Agent Landing Zone Ingestion v2.6.0` or
`agent-app-ingestion v2.6.0`.

## Changelog lifecycle

`CHANGELOG.md` follows Keep a Changelog and uses `Added`, `Changed`, `Fixed`,
and `Removed` when applicable.

On `develop`:

- maintain exactly one `## [Unreleased]` section;
- add every user-, operator-, deployment-, contract-, or release-relevant
  change under it;
- do not create a future numbered release section.

On `release/x.y.z`:

- replace the staged `## [Unreleased]` heading with
  `## [vX.Y.Z] - YYYY-MM-DD`;
- do not create a new `Unreleased` section on the release branch;
- synchronize the release branch, `VERSION`, changelog, tag, and GitHub
  Release title.

On `main`:

- `CHANGELOG.md` must never contain `[Unreleased]`;
- finding `[Unreleased]` on `main` is a release-process error.

After a release merge, recreate the empty `Unreleased` section separately on
`develop`.

Changelog entries must start with a descriptive bold title and explain what
changed and why it matters. Avoid vague entries such as "minor updates" or
"fixes."

## Release safety

For an `Azure/agent-landing-zone` umbrella release, the exact candidate must pass its required CI and applicable unit, integration, quality, security, contract, and compatibility checks before the pre-release is published. The standard live Azure validation is not a pre-release publication gate. After publication, dispatch `.github/workflows/release-validation.yml` with both providers and promotion enabled. Only that workflow may promote the release to Latest, after both Bicep and Terraform pass. Component-specific publication, validation, compatibility, rollback, and human approval requirements remain in force.


Release preparation contains metadata and compatibility work only. Read the
release number from the task and current repository state; never infer it from
stale examples.

Before publishing:

- validate the exact ingestion commit or image with the compatible Agent Landing Zone
  umbrella/component versions;
- capture test, build, and deployment evidence appropriate to the change;
- verify rollback or roll-forward steps;
- remove personal Azure environment and resource-group names from public
  notes;
- obtain explicit human approval before creating a tag, GitHub Release,
  package, image, or production deployment.

## Documentation consistency

Documentation must describe current shipped behavior.

- All application user, operator, and developer guides live on `main` in
  [`Azure/AI-Landing-Zones`](https://github.com/Azure/AI-Landing-Zones/tree/main/docs/agent-landing-zone)
  and are published at
  https://azure.github.io/AI-Landing-Zones/agent-landing-zone/.
- Component READMEs contain concise service descriptions and central links,
  not startup, API, quality, audit, or maintenance-adoption manuals.
- The [Monitoring & audit guide](https://azure.github.io/AI-Landing-Zones/agent-landing-zone/application-monitoring/)
  owns audit guidance. Keep it synchronized with executable local contracts,
  telemetry, and tests.
- Keep internal engineering instructions, ADRs, schemas, contracts, governance,
  workflows, policies, and changelogs local.
- Update relevant documentation in the same coordinated change when a format,
  configuration key, default, index field, deployment step, operator flow,
  contract, or breaking behavior changes.
- Search the published documentation source for old names and affected keys.
- Do not duplicate central application guides in component documentation.

A change with user, operator, or developer impact is incomplete until documentation is
updated or repository and published-doc searches demonstrate that no page is
affected.