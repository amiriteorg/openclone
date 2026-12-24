# openclone — Project Plan

> **Update, 24 December 2026.** openclone is now the skills and systems for creating open alternatives with AI, not mainly a packager. It builds software with Craft Anything and hardware with Bonkbuild: see [engines.md](engines.md). Four parts of this plan are out of date and haven't been rewritten:
>
> - **Scope.** Hardware is in scope too. Software comes first.
> - **Wave 1 and the roadmap.** [build-list.md](build-list.md) replaces them. Most Wave 1 tools already have an open alternative.
> - **The decision tree.** [method.md](method.md) replaces it. A project with paid parts no longer counts as an alternative.
> - **Finding as the default.** The catalogue does the finding. The work is building, forking, maintaining and helping.

## 1. Vision

openclone is an umbrella initiative that produces open source, free, high-quality alternatives to widely used paid software tools. Goal: for every category with a dominant paid product, openclone ships a self-hostable, community-driven alternative that reaches at least "good enough for daily professional use" quality, with zero license cost and full data ownership.

Principles:

- Free and open source (permissive defaults, copyleft where network effects demand it, e.g. AGPL for SaaS-able tools).
- Quality bar: a clone is only "released" when it covers the top 10 workflows of the paid tool and onboards a non-technical user in under 10 minutes.
- Two-track strategy, in order: for any paid tool, first find an already-made open source project covering that need and adopt/harden it; only build from scratch when no viable project exists. Building is the fallback, finding is the default.
- Community-driven: each clone is its own sub-project with its own maintainers, funded via Open Collective or GitHub Sponsors.

## 2. Scope

In scope: desktop tools, developer tools, SaaS products with viable self-hosted architectures, and CLI utilities.

Out of scope: tools whose value is proprietary data or network (e.g. credit bureaus, ad platforms); tools where a strong open alternative already exists (those get promoted, not rebuilt).

### Prioritization model

Score each candidate paid tool on:

1. Market pain: subscription cost x user base (how much money users would save).
2. Feasibility: technical complexity of the core (1-5, lower is better).
3. Community energy: existing open source projects, forks, or demand signals (Reddit/HN complaints, alternativeto.net ratings).
4. Switching cost: data import paths, file format compatibility.

Start with 2/1 feasible, high-pain candidates to build momentum, then move up the difficulty curve.

### Wave 1 candidates (12 months)

| Paid tool | openclone target | Feasibility | Notes |
|---|---|---|---|
| Adobe Photoshop (light use) | GIMP/Krita wrapper, better UX layer | Medium | Do not clone full PS; target photo workflow |
| Microsoft Office | Collabora/OnlyOffice integration distro | Low | Ship a turnkey "office server" appliance |
| Notion | AppFlowy/Affine deployment + templates | Low | Integration and hosting work, not greenfield |
| Figma (light) | Penpot hardening + onboarding | Medium | Penpot exists; invest UX + libraries |
| GitHub (private repos) | Gitea/Forgejo appliance | Low | Turnkey installer + migration tooling |
| Tableau / Power BI | Metabase/Superset appliance | Medium | Focus on the 20% of dashboards people actually build |
| Jira | OpenProject appliance + import tool | Medium | Jira export importer is the killer feature |
| Zapier | n8n appliance + recipe marketplace | Medium | Self-host n8n + curated template packs |
| Obsidian | Logseq / own markdown core | Low | Plugin compatibility layer |

Licence check, 24 December 2026. At least four of these upstreams are not open source throughout, which matters because everything openclone ships has to be:

- **n8n** is under the [Sustainable Use License](https://github.com/n8n-io/n8n/blob/master/LICENSE.md), which limits use to internal business, non-commercial or personal purposes. That is not an open source licence. The Zapier row needs a different upstream or an explicit exception before work starts. Candidates: Activepieces (MIT outside its `ee` directories) and Node-RED (Apache-2.0).
- **AppFlowy**'s app is AGPL-3.0, but its open source server is [archived](https://github.com/AppFlowy-IO/AppFlowy-Cloud). Self-hosting now runs on a closed-source server with a one-seat free tier, so it can't be the base of a team appliance.
- **AFFiNE**'s server is [MPL-2.0 only where it ships in the Community Edition](https://github.com/toeverything/AFFiNE/blob/canary/packages/backend/server/LICENSE); the rest needs a paid subscription.
- **Metabase** is [AGPL outside its `enterprise` directory](https://github.com/metabase/metabase/blob/master/LICENSE.txt). An appliance must use the open source build, not `metabase-enterprise`.

Later waves: CAD (FreeCAD hardening), video editing (Blender/shotcut), math/MATLAB (SageMath/Jupyter), vector illustration (Inkscape).

## 3. Build vs Find: the decision framework

Every candidate paid tool runs through this decision tree before any code is written:

```mermaid
flowchart TD
  T["Paid tool identified"] --> Q1{"Viable OSS project exists?"}
  Q1 -- "Yes, mature" --> FIND_A["FIND: adopt + appliance"]
  Q1 -- "Yes, immature" --> FIND_B["FIND: contribute upstream, fund maintainers"]
  Q1 -- "Partial coverage" --> HYBRID["HYBRID: extend + fill the gap"]
  Q1 -- "No" --> BUILD["BUILD: greenfield clone"]
  FIND_A --> SHIP{"Meets quality bar?"}
  FIND_B --> SHIP
  HYBRID --> SHIP
  BUILD --> SHIP
  SHIP -- "No" --> GAP["Gap fund: docs, UX, importers"]
  GAP --> SHIP
  SHIP -- "Yes" --> REL["Release as openclone for that need"]
```

### Track A — Find (default)

Search alternativeto.net, Awesome lists, F-Droid, and upstream ecosystems for existing projects. If one covers the need at any maturity, openclone's job becomes:

- Adoption: turnkey appliance (Docker Compose installer, backups, updates, SSO).
- Contribution: fund maintainers, merge UX and doc improvements upstream instead of forking.
- Migration: build the importer from the paid tool.

Track A delivers roughly 70% of openclone value at ~10% of Track B cost.

### Track B — Build (fallback)

Only when no OSS project covers the core workflows, or the existing one is abandoned and license-incompatible with revival. Greenfield builds get a strict scope: top 10 workflows of the paid tool, nothing else for v1. Current Track B candidates from the Wave 1 table: the Obsidian-class markdown PKM core (only if Logseq/Affine integration fails), and the Jira importer tooling itself, which no upstream project owns.

Every Wave 1 entry in the table above is a Track A (Find) or hybrid decision except where noted. Track B is expected to stay under 20% of total effort in year one.

### Architecture

openclone is not a monorepo of clones. It is three layers:

1. Clone projects — independent repos, one per tool category, each wrapping or hardening an upstream OSS project.
2. openclone Core — shared infrastructure: single sign-on (OIDC), shared component library, telemetry (opt-in), docs framework, update channel, backup/migration tooling.
3. openclone Hub — a distribution site at openclone.sh: one-command installs (Docker Compose / Nix / install.sh), category pages, migration guides from each paid tool, and quality benchmarks.

```mermaid
flowchart TD
  Hub["openclone Hub (distribution + install)"] --> CloneA["Clone: Office"]
  Hub --> CloneB["Clone: Notion"]
  Hub --> CloneC["Clone: BI"]
  CloneA --> Core["openclone Core (SSO, docs, backup, update channel)"]
  CloneB --> Core
  CloneC --> Core
  Core --> Upstream["Upstream OSS projects (Collabora, Affine, Metabase, ...)"]
```

Standard per-clone stack: Docker Compose first, Kubernetes Helm chart second, all data in open formats, automatic backups, and a migration tool importing from the paid tool.

## 4. Legal and brand strategy

- Never use trademarked names/logos of paid tools in product names or marketing. Positioning text may say "an open alternative to X" (nominative fair use), names cannot.
- Clean-room where relevant: contributors who worked on the paid tool's codebase cannot contribute to its clone in the same domain.
- No reverse engineering of protected protocols where laws prohibit it; build on documented formats and interoperability carve-outs (Article 6 of the EU Software Directive, 2009/24/EC; section 1201(f) of the US DMCA).
- AGPL for anything a SaaS vendor could otherwise re-enclose; MIT/Apache for libraries.

## 5. Roadmap

```mermaid
gantt
  title openclone Roadmap (12 months)
  dateFormat YYYY-MM
  section Foundation
  Governance, repo, CI, Core SSO :oc_core, 2027-01, 3M
  Hub skeleton + 3 appliances :oc_hub, 2027-02, 2M
  section Wave 1
  Office appliance :oc_office, 2027-03, 3M
  Gitea appliance + migration :oc_git, 2027-04, 3M
  Notion appliance :oc_notion, 2027-05, 3M
  Jira importer + OpenProject :oc_jira, 2027-06, 4M
  BI appliance :oc_bi, 2027-07, 4M
  section Growth
  Quality benchmarks + certification :oc_qa, 2027-09, 3M
  Community maintainer program :oc_com, 2027-10, 3M
```

## 6. Team and roles

- Initiative lead: owns roadmap, wave selection, cross-clone standards.
- Per-clone maintainer (1-2 each): owns one appliance, its upstream relationship, and its migration tool.
- Core team (2): SSO, update channel, docs framework, CI.
- Community: migration guide authors, template pack authors, translators.

Start with 3 people (lead + 2 core), first maintainers recruited from upstream communities of the chosen Wave 1 projects rather than hired.

## 7. Funding

- Open Collective per clone + umbrella.
- NLnet / NGI Zero grants fit the mission exactly; apply after first two appliances ship.
- No open-core: everything shipped is free. Funding covers maintainers, hosting for the Hub, and security audits.

## 8. Quality bar (release criteria per clone)

1. Installs with one command on a clean Linux/macOS/Windows box.
2. Migrates data from the paid tool (import path documented).
3. Covers top 10 workflows of the paid tool, verified by 5 external testers.
4. Security audit or automated dependency + container scanning clean.
5. Docs: getting started, migration guide, FAQ "what you lose when switching".

## 9. Risks

| Risk | Mitigation |
|---|---|
| Upstream projects reject integration | Fork policy documented; contribute upstream first, fork only when stalled |
| "High quality" fails vs paid polish | Honest benchmarks published per release; invest in onboarding UX, not feature parity lists |
| Trademark action | Naming review before each launch; no logos, no "clone of X" in names |
| Maintainer burnout | Paid maintainers via grants, cap scope per clone, upstream co-maintainers |
| Scope explosion ("all paid tools") | Hard wave system: max 3 clones in flight until each hits release criteria |

## 10. Success metrics (12 months)

- 3 clones at v1.0 meeting the quality bar.
- 10,000 cumulative installs via Hub.
- 50 migration guides published.
- 2 grants secured; at least 2 paid maintainers.
- Upstream contributions: 30+ merged PRs into existing OSS projects.
