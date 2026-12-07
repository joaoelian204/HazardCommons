# HazardCommons

> **Open infrastructure for discovering, preserving, exploring, and reusing authoritative natural-hazard and disaster-impact data.**

[![License: Apache-2.0](https://img.shields.io/badge/Code-Apache--2.0-blue.svg)](LICENSE)
[![Status](https://img.shields.io/badge/status-early%20development-orange.svg)](#project-status)
[![Data policy](https://img.shields.io/badge/data-source--attributed-informational.svg)](#data-integrity-and-provenance)

HazardCommons is an open-source, independently maintained data-integration project. It helps researchers, students, developers, journalists, educators, and public-interest organizations discover and work with authoritative information about natural hazards and their documented impacts.

The project does **not** create official observations, replace source institutions, issue emergency alerts, or claim to predict disasters. It collects publicly accessible source material where permitted, preserves references to the original records, documents transformations, and publishes reproducible, machine-readable datasets and tools.

Its first implementation is intentionally small: one developer, local-first workflows, no paid always-on server, and a carefully scoped pilot before global expansion.

---

## Contents

- [Why HazardCommons exists](#why-hazardcommons-exists)
- [Project principles](#project-principles)
- [What the project is—and is not](#what-the-project-is--and-is-not)
- [Who may benefit](#who-may-benefit)
- [Scope and roadmap](#scope-and-roadmap)
- [Data sources and source registry](#data-sources-and-source-registry)
- [Data integrity and provenance](#data-integrity-and-provenance)
- [Data architecture](#data-architecture)
- [Canonical data model](#canonical-data-model)
- [Event matching and relationships](#event-matching-and-relationships)
- [Technology stack](#technology-stack)
- [Repository structure](#repository-structure)
- [Local development](#local-development)
- [Data pipeline](#data-pipeline)
- [Quality assurance and testing](#quality-assurance-and-testing)
- [Publishing and distribution](#publishing-and-distribution)
- [Research and analytical safeguards](#research-and-analytical-safeguards)
- [Security, privacy, and operational limits](#security-privacy-and-operational-limits)
- [Licensing and attribution](#licensing-and-attribution)
- [Contributing](#contributing)
- [Governance and scientific review](#governance-and-scientific-review)
- [Known limitations](#known-limitations)
- [Roadmap](#roadmap)
- [Acknowledgements](#acknowledgements)

---

## Why HazardCommons exists

Information about earthquakes, volcanic activity, rainfall, floods, landslides, droughts, and disaster impacts is distributed across many institutions, catalogues, reports, portals, and file formats.

A researcher may need to consult several sources to answer a relatively simple question:

- What events were recorded in a particular territory and period?
- Which institution published each observation?
- What is the original record or report?
- What information about affected people, housing, or economic losses was officially documented?
- Which fields are missing because they were never reported?
- Can another person reproduce the dataset and understand how it was assembled?

HazardCommons aims to reduce this fragmentation by providing a documented, open, reusable access layer.

The project focuses on **data discovery, provenance, interoperability, reproducibility, and responsible analysis**. It does not claim that all sources can be reconciled perfectly or that all countries provide data with the same coverage, quality, format, or update frequency.

## Project principles

### 1. Original sources remain authoritative

Every observation must remain attributable to its publishing institution and original record, file, API response, or report whenever that information is available.

HazardCommons is an independent integration layer. Its records must never be presented as official records issued by the source institution.

### 2. Never fabricate missing information

Unknown values remain unknown.

- Missing values are represented as `NULL`/`null`, not zero.
- An unavailable breakdown must not be estimated and presented as observed data.
- A missing demographic category must not be inferred from aggregate totals.
- A value derived by calculation must be identified as derived, with its formula and inputs.
- Estimates published by a source must be labelled as estimates from that source, not as verified counts.

**Zero and unknown are different states.** A reported value of zero must not be converted into a missing value, and a missing value must not be converted into zero.

### 3. Preserve source material; document transformations

The pipeline may parse, normalize, validate, index, and convert source material into interoperable formats. It must not silently overwrite or alter the original source record.

Where redistribution is legally permitted, preserve an immutable copy of the downloaded source artifact and its checksum. Where redistribution is not permitted or the source terms are unclear, preserve metadata, the official URL, retrieval details, and a checksum when legally and technically appropriate—do not republish the restricted artifact.

Normalized data are **derived representations**, not replacements for source records.

### 4. Separate physical hazard observations from human impacts

A physical event and its documented consequences are different kinds of information.

For example, earthquake magnitude does not by itself describe the number of people affected. Consequences depend on exposure, vulnerability, building conditions, local context, and many other factors.

HazardCommons therefore stores physical observations and impact records separately, then links them only when the evidence and matching method are documented.

### 5. Make uncertainty visible

Every record and relationship should communicate what is known, what is missing, what was transformed, and how confidently records were associated.

A spatial or temporal match is not automatically proof of causation.

### 6. Reproducibility over impressive dashboards

A result is useful only if another person can trace it to its sources, understand the processing steps, and reproduce it from a documented release or pipeline version.

The web interface is secondary to trustworthy data, stable schemas, clear documentation, and usable exports.

### 7. Build for a solo maintainer first

The initial architecture must be understandable, affordable, testable, and operable by one developer on ordinary hardware.

Distributed infrastructure, always-on APIs, orchestration platforms, and complex services are not initial requirements.

---

## What the project is—and is not

| HazardCommons is | HazardCommons is not |
|---|---|
| An open catalogue and integration layer | An official government or scientific authority |
| A way to discover and reuse source datasets | The original producer of observations |
| A documented transformation pipeline | A system that silently corrects source data |
| A reproducible research aid | A substitute for scientific peer review |
| A tool for exploratory analysis | A causal-inference engine by default |
| A local-first data toolkit | An emergency warning service |
| A platform that links to source evidence | A guarantee that every source is complete or current |

**Important:** HazardCommons must not be used as the sole source for emergency decisions, evacuation decisions, public warnings, or other safety-critical actions. Users must consult the responsible official authorities.

## Who may benefit

- University students preparing research projects, theses, and coursework.
- Researchers studying hazard frequency, territorial exposure, and documented impacts.
- Developers building applications that need structured hazard data.
- Educators preparing evidence-based learning materials.
- Civil-society organizations exploring publicly documented impacts.
- Public institutions and local organizations that need to discover existing data sources.
- Open-data contributors who want to improve connectors, schemas, translations, and documentation.

A successful first release does not need millions of users. It should solve a real, clearly scoped problem for at least one person and make that solution reusable by others.

---

## Scope and roadmap

HazardCommons should grow in verified increments rather than promise worldwide coverage before it can demonstrate reliable ingestion.

### Initial minimum viable product (MVP)

The first public milestone should be deliberately narrow:

1. A documented source registry.
2. One working connector to a stable, documented public source (USGS earthquake catalogue is a candidate).
3. A raw-source metadata record for every retrieval.
4. A normalized physical-event dataset.
5. Validation and automated tests.
6. Reproducible Parquet output and a machine-readable manifest.
7. A command-line workflow that works locally.
8. Documentation showing how to reproduce a release and inspect its provenance.

The first MVP does **not** need a web application, public API, MCP server, global impact database, or complex geospatial dashboard.

### Ecuador pilot

After the first connector and data contract are reliable, evaluate an Ecuador pilot using sources such as:

- Instituto Geofísico de la Escuela Politécnica Nacional (IG-EPN).
- Instituto Nacional de Estadística y Censos (INEC).
- Secretaría Nacional de Gestión de Riesgos (SNGR), subject to the availability and terms of the specific datasets and reports.
- Instituto Nacional de Meteorología e Hidrología (INAMHI), subject to source accessibility and terms.

The existence of an institution or a public website does not guarantee a stable API, bulk download, machine-readable format, redistribution permission, or historical completeness. Each connector must pass the source onboarding process before being marked as operational.

### Later capabilities

Only after the data foundation is reliable:

- Additional hazard domains and countries.
- Impact records and documented event associations.
- Territorial reference datasets.
- Local analytical queries with DuckDB.
- Optional MCP tools for AI-assisted discovery and querying.
- Optional investigation interface with maps and charts.
- Optional hosted API or data distribution service if actual usage justifies the cost.

---

## Data sources and source registry

Potential sources are listed below as **candidates to evaluate**, not as a claim that every connector is implemented, currently available, or approved for redistribution.

| Domain | Candidate source | Potential use | Onboarding requirement |
|---|---|---|---|
| Earthquakes | [USGS Earthquake Hazards Program](https://earthquake.usgs.gov/) | Event catalogues, locations, magnitude, depth, timestamps, and linked products | Confirm endpoint, query limits, fields, update behavior, attribution, and applicable terms |
| Global multi-hazard events | [GDACS](https://www.gdacs.org/) | Global disaster alerts and event information | Confirm API availability, schema, licensing, and whether records are alerts, observations, or estimates |
| Volcanoes | [Smithsonian Global Volcanism Program](https://volcano.si.edu/) | Volcano catalogue and eruption-history references | Confirm available download mechanism, data terms, update schedule, and field definitions |
| Climate and ocean | [NOAA Climate Prediction Center](https://www.cpc.ncep.noaa.gov/) | Climate indices and official climate products | Record exact product, units, period, methodology, and terms |
| Meteorological reanalysis | [Copernicus Climate Data Store](https://cds.climate.copernicus.eu/) | Reanalysis products, subject to dataset-specific access | Check dataset licence, account/API requirements, attribution, and download volume |
| Weather and climate access layer | [Open-Meteo](https://open-meteo.com/) | Convenient access to selected weather and climate datasets | Treat it as a data service/provider; document the underlying dataset and Open-Meteo terms separately |
| Disaster impacts | [EM-DAT](https://www.emdat.be/) | Structured disaster-impact records | Review registration, access conditions, permitted use, citation requirements, and redistribution restrictions before integration |
| Disaster impacts | [DesInventar Sendai](https://www.desinventar.net/) | National/subnational disaster-loss information where available | Verify country coverage, access method, record definitions, and terms |
| Ecuador statistics | [INEC](https://www.ecuadorencifras.gob.ec/) | Administrative divisions and official population/statistical references | Identify the exact publication/version and its licence or reuse terms |
| Ecuador seismic/volcanic information | [IG-EPN](https://www.igepn.edu.ec/) | National event catalogues, bulletins, and reports | Verify data access, formats, publication dates, attribution, and reuse conditions |
| Ecuador risk information | [SNGR](https://www.gestionderiesgos.gob.ec/) | Situation reports and official impact information | Verify each report/dataset, its publication date, structure, and reuse conditions |
| Ecuador meteorology/hydrology | [INAMHI](https://www.inamhi.gob.ec/) | Meteorological and hydrological information | Verify available products, access, metadata, and terms |

### Source onboarding checklist

A connector must not be labelled `active` merely because a URL exists. Before activation, document:

- Institution and responsible publisher.
- Exact dataset/product name.
- Official landing page and endpoint or download URL.
- Access mechanism: API, bulk file, portal download, report, or manual publication.
- Format and schema.
- Geographic and temporal coverage.
- Update frequency as documented by the provider, not guessed.
- Units, definitions, classifications, and known limitations.
- Publication date and, if available, version.
- Licence or terms of use, including redistribution restrictions.
- Required attribution and citation format.
- Rate limits, authentication, and operational constraints.
- Last successful retrieval and last schema validation.
- Whether raw files may be stored and redistributed.

If a source's terms are unclear, the connector must not redistribute its source files or derived dataset until the issue is resolved. It may be possible to publish metadata and links only, but that decision must be documented.

### Source status vocabulary

Use a consistent status in `sources.yaml` and the generated catalogue:

- `candidate`: identified but not yet evaluated.
- `under_review`: access, schema, or legal terms are being assessed.
- `active`: connector is tested and meets the onboarding requirements.
- `degraded`: source is intermittently unavailable or has a known issue.
- `paused`: ingestion is intentionally disabled.
- `retired`: no longer maintained; historical releases remain documented where permitted.

A source's `active` status means the connector is operational; it does not mean the source is complete, error-free, or scientifically sufficient for every research question.

---

## Data integrity and provenance

This is the most important part of HazardCommons.

### Four distinct layers of information

1. **Source artifact:** the exact file or response obtained from the source, if retention and redistribution are permitted.
2. **Source record:** the record as represented by the provider, retaining its original identifier and original values where practical.
3. **Normalized record:** a structured representation mapped to HazardCommons' common schema.
4. **Derived result:** a calculation, aggregation, spatial assignment, or analytical output produced from identified inputs.

These layers must not be confused. A normalized value is not necessarily the provider's original representation, and a derived result is not a directly observed value.

### Provenance fields

Every ingested record should carry, where available:

| Field | Meaning |
|---|---|
| `source_id` | Stable identifier for the registered source |
| `source_record_id` | Original identifier assigned by the provider |
| `source_record_url` | Direct link to the original record, if available |
| `source_dataset` | Exact source product or dataset name |
| `source_published_at` | Publication/update timestamp supplied by the source |
| `retrieved_at` | UTC timestamp when HazardCommons retrieved the material |
| `source_version` | Source dataset/version, if supplied |
| `source_file_sha256` | Checksum of the retained original artifact, if applicable |
| `pipeline_version` | Version/commit of the code that processed the record |
| `schema_version` | Version of the normalized data contract |
| `transformation_id` | Identifier for the transformation applied |
| `license_id` | Licence/terms reference associated with the source |
| `record_status` | Current ingestion/validation status |

Do not invent a source publication date. If it is not available, leave it null and preserve the retrieval timestamp separately.

### Immutable raw data policy

- Never edit a downloaded source artifact in place.
- Never silently replace a previous raw snapshot.
- Store retrieval time and SHA-256 checksum.
- Preserve the source URL and source metadata.
- Use content-addressed or versioned storage where appropriate.
- If a source corrects or removes a record, preserve the history of what HazardCommons previously retrieved when legally permitted, and record the newly observed state.
- If retention is prohibited, keep only the information that the source terms permit.

### Corrections and changed source records

A provider may revise an event magnitude, update an impact estimate, correct coordinates, or remove a record.

HazardCommons must not hide this history. The system should record:

- Previous retrieved version or checksum, where retention is allowed.
- Newly retrieved version or checksum.
- Retrieval times.
- Changed fields, where comparison is possible.
- Source publication/update metadata.
- Pipeline release that observed the change.

Do not describe a provider's correction as a HazardCommons correction. Clearly attribute the change to the source when that is known.

### Derived data are explicitly labelled

For every derived field or dataset, document:

- Formula or transformation.
- Input columns and source records.
- Units.
- Spatial and temporal assumptions.
- Missing-value behavior.
- Software and schema versions.
- Known limitations.

A derived value must never be presented as if it were directly reported by an institution.

---

## Data architecture

HazardCommons uses a **local-first, batch-oriented architecture**. The pipeline can run on a developer's computer and can optionally be scheduled through GitHub Actions.

There is no requirement for an always-on backend in the initial release.

```text
                    OFFICIAL DATA PROVIDERS
        USGS | GDACS | NOAA | INEC | IG-EPN | Others
                              |
                              v
                    SOURCE CONNECTORS
             API / bulk files / permitted reports
                              |
                              v
                     BRONZE: SOURCE LAYER
             Original artifacts or permitted metadata
                 Retrieval log + SHA-256 checksums
                              |
                              v
                    SILVER: NORMALIZED LAYER
             Common schemas, types, units, identifiers
              Validation + deduplication + provenance
                              |
                              v
                       GOLD: PUBLISHED
                Versioned Parquet / GeoParquet files
                  Manifest + data dictionary + hashes
                              |
                +-------------+-------------+
                |             |             |
                v             v             v
             DuckDB        CLI/API*       Studio*
           Local SQL      Optional       Optional
                |
                v
         Research / exports / reproducible analysis

        * Optional future components; not required for MVP.
```

### Bronze — source layer

Purpose: preserve what was retrieved and document where it came from.

Possible contents:

- Raw JSON, CSV, GeoJSON, NetCDF, or other permitted source artifacts.
- Source metadata.
- Retrieval logs.
- Checksums.
- Retrieval errors and response metadata.

Do not assume every source permits local retention or public redistribution. The source registry controls what can be stored and published.

### Silver — normalized layer

Purpose: make records interoperable without concealing their origin.

Operations may include:

- Parsing and type conversion.
- Standardizing timestamps to UTC while retaining original time information when relevant.
- Standardizing units only when conversion is explicit and documented.
- Normalizing field names.
- Mapping source hazard classifications to a versioned common taxonomy.
- Validating coordinate and physical-value ranges.
- Detecting duplicates without deleting source records.
- Assigning spatial indexes as derived metadata.
- Preserving nulls and source-specific fields.

Source-specific fields should not be discarded just because they do not fit the common schema. Preserve them in a documented extension field or source-specific table.

### Gold — published layer

Purpose: distribute versioned, documented, analysis-ready representations.

Recommended formats:

- **Parquet** for columnar analytical data.
- **GeoParquet** for supported geospatial data, following the applicable specification.
- JSON for manifests, catalogues, and small metadata resources.
- CSV only for convenient small exports, not as the sole canonical storage format.

Gold data must be reproducible from identified inputs and a documented pipeline version.

### Storage strategy for a solo developer

Start with the simplest possible arrangement:

- Local filesystem for development and temporary processing.
- Git repository for code, schemas, tests, documentation, and small manifests.
- GitHub Releases for versioned public artifacts when appropriate and within current platform limits.
- GitHub Actions only for small, bounded automation jobs.
- Optional object storage later, after measuring actual dataset size, bandwidth, request volume, and cost.

Do **not** commit large or frequently changing datasets directly to normal Git history. Do not assume that a hosting provider's free tier is permanent or sufficient. Check current quotas, terms, and pricing before relying on any service.

---

## Canonical data model

The schema should begin with a small number of stable entities and evolve through explicit schema versions.

The following is a logical starting point, not a claim that all source connectors already provide every field.

### 1. `sources`

One row per registered source product or dataset.

Suggested fields:

- `source_id` — stable internal identifier.
- `institution_name`.
- `dataset_name`.
- `official_landing_url`.
- `access_url` — nullable.
- `access_method`.
- `format`.
- `license_id` — nullable when unknown.
- `terms_url`.
- `attribution_text`.
- `coverage_start` / `coverage_end` — nullable.
- `documented_update_frequency` — nullable.
- `source_status`.
- `last_checked_at`.
- `last_successful_retrieval_at`.
- `known_limitations`.

### 2. `source_records`

One row per original provider record or source artifact reference.

Suggested fields:

- `source_record_key` — internal stable key.
- `source_id`.
- `source_record_id` — provider's original identifier.
- `source_record_url`.
- `source_published_at`.
- `retrieved_at`.
- `source_version`.
- `source_file_sha256`.
- `raw_artifact_reference` — nullable and subject to licence.
- `original_payload_reference` — nullable.
- `record_fingerprint`.
- `ingestion_status`.

### 3. `physical_events`

One canonical event representation, where a defensible event identity can be established.

Suggested fields:

- `event_id`.
- `hazard_taxonomy_code`.
- `hazard_type`.
- `event_start_utc`.
- `event_end_utc` — nullable.
- `latitude` / `longitude` — nullable where not applicable or unavailable.
- `geometry` — nullable.
- `location_precision` — nullable.
- `country_iso3` — nullable.
- `admin_level_1_code` / `admin_level_2_code` — nullable.
- `primary_metric_value` — nullable.
- `primary_metric_unit` — nullable.
- `source_specific_attributes` — structured extension.
- `identity_status`.

Do not force every hazard into one universal metric. Earthquake magnitude, rainfall, river discharge, volcanic explosivity, and tsunami wave height are not interchangeable.

### 4. `event_source_links`

Links one canonical event to one or more original source records.

Suggested fields:

- `event_id`.
- `source_record_key`.
- `link_method`.
- `link_confidence` — nullable, with a documented scale.
- `review_status`.
- `evidence_reference`.
- `created_by_pipeline_version`.

This table is important because two institutions may describe the same real-world event using different identifiers, names, timestamps, or locations.

### 5. `impact_records`

One source-attributed impact observation for a defined event and geographic/temporal scope.

Suggested fields:

- `impact_id`.
- `event_id` — nullable until a defensible association exists.
- `source_record_key`.
- `country_iso3`.
- `admin_level_1_code` / `admin_level_2_code` / `admin_level_3_code` — nullable.
- `geographic_scope_type`.
- `observation_period_start` / `observation_period_end`.
- `deaths_total`.
- `missing_total`.
- `injured_total`.
- `affected_people`.
- `displaced_people`.
- `affected_families`.
- `displaced_families`.
- `houses_destroyed`.
- `houses_damaged`.
- `economic_loss_value`.
- `economic_loss_currency`.
- `economic_loss_price_year` — nullable.
- `demographic_breakdown` — nullable structured data, only when source-reported.
- `confidence_or_qualification_as_reported`.
- `data_status`.

Not every source reports every measure. Fields remain null when unreported or unavailable. Do not infer people counts from family counts or vice versa unless a separate, clearly labelled estimate is explicitly requested and methodologically justified.

### 6. `event_relationships`

Stores relationships between events without automatically claiming causality.

Suggested fields:

- `relationship_id`.
- `event_a_id`.
- `event_b_id`.
- `relationship_type`.
- `relationship_method`.
- `temporal_distance`.
- `spatial_distance`.
- `evidence_reference`.
- `confidence_level` — nullable.
- `review_status`.
- `causal_claim_status` — default `not_established`.

### 7. `transformations`

Documents reproducible processing operations.

Suggested fields:

- `transformation_id`.
- `pipeline_version`.
- `schema_version`.
- `operation_name`.
- `operation_parameters`.
- `input_fingerprints`.
- `output_fingerprints`.
- `executed_at`.
- `validation_summary`.

### Schema design rules

- Use explicit units in field names or metadata.
- Use UTC for normalized timestamps, while preserving source time-zone information where relevant.
- Preserve source identifiers exactly as supplied.
- Keep internal identifiers separate from provider identifiers.
- Never use a rounded coordinate or timestamp as the sole event identity.
- Use decimal types where precision requirements justify them.
- Version breaking schema changes.
- Document every enum and taxonomy version.
- Keep source-specific fields available instead of silently dropping them.

---

## Event matching and relationships

Cross-source matching is one of the most scientifically sensitive parts of the project.

A matching algorithm may propose that two source records describe the same event. It must not silently merge them or claim certainty without evidence.

### Recommended matching stages

1. **Exact provider reference:** use explicit cross-references supplied by a source, where available.
2. **Candidate generation:** identify possible matches using hazard type, time window, geographic distance, and relevant measurements.
3. **Scoring:** calculate a documented match score from available evidence.
4. **Decision:** classify as confirmed, probable, rejected, or unresolved according to explicit rules.
5. **Audit:** preserve the records, evidence, method, algorithm version, and review history.

### Matching is not causation

A flood occurring after an earthquake within a chosen radius does not prove that the earthquake caused the flood.

Rules such as “within 50 km and 90 days” may be useful for exploratory candidate generation, but they are not scientific proof. Thresholds must be configurable, justified for the hazard domain, and displayed to the user.

A relationship should be described as causal only when supported by appropriate evidence and a defensible scientific method. Otherwise use neutral language such as “temporally/spatially associated” or “candidate relationship.”

### Avoid false precision

- Do not assign a parish or canton solely from a coarse coordinate without recording the method and uncertainty.
- Do not assume a point location represents the full affected area.
- Do not interpret H3 cells as administrative boundaries.
- Do not compare impact totals with different geographic scopes as if they were equivalent.
- Do not assume two reports cover the same observation period.

---

## Technology stack

The initial stack is intentionally conservative and Python-centred.

| Layer | Technology | Why it is used |
|---|---|---|
| Language | Python 3.12+ | Accessible ecosystem for data engineering and scientific work |
| Environment/dependencies | `uv` | Reproducible and fast Python project management |
| Dataframes | Polars | Efficient columnar transformations |
| Columnar interchange | PyArrow | Arrow and Parquet support |
| Storage format | Parquet + Zstandard | Compact analytical datasets |
| Geospatial data | GeoParquet, Shapely, GeoPandas as needed | Standardized geometry handling |
| Spatial indexing | H3, optional | Efficient spatial grouping and indexing; not a substitute for source geometry |
| Query engine | DuckDB | Local SQL analytics over Parquet |
| Schemas | Pydantic and/or PyArrow schemas | Explicit data contracts |
| Data validation | Pandera | Tabular validation rules |
| CLI | Typer | Simple local commands |
| HTTP | `httpx` | API access with explicit timeouts and retries |
| Tests | pytest | Automated correctness checks |
| Documentation | Markdown; generated data dictionary | Low-friction open-source documentation |
| Automation | GitHub Actions, optional | Bounded scheduled ingestion and checks |

### Tools deliberately deferred

These may be valuable later, but they are not required to prove the core idea:

- FastAPI public service.
- Angular web application.
- DuckDB-WASM browser analytics.
- MapLibre GL JS and Deck.gl.
- Apache ECharts.
- MCP server.
- Redis, message brokers, Kubernetes, and always-on databases.
- Cloud object storage.

The project should add a component only when a demonstrated user need justifies its maintenance and operational cost.

### Why not start with a large backend?

A database server, API, authentication system, and frontend would increase the amount of software to maintain before the project has demonstrated that its datasets are trustworthy and useful.

For the first milestone, a user should be able to clone the repository, run a connector, inspect the provenance, query a Parquet file, and reproduce the output locally.

---

## Repository structure

A suggested initial monorepo layout:

```text
hazardcommons/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   └── workflows/
│       ├── tests.yml
│       └── scheduled-ingestion.yml
├── config/
│   ├── sources.yaml
│   └── pipeline.yaml
├── data/
│   ├── README.md
│   └── .gitkeep
├── docs/
│   ├── DATA_POLICY.md
│   ├── DATA_DICTIONARY.md
│   ├── SOURCE_ONBOARDING.md
│   ├── ARCHITECTURE.md
│   ├── REPRODUCIBILITY.md
│   └── decisions/
├── src/
│   └── hazardcommons/
│       ├── __init__.py
│       ├── cli.py
│       ├── config/
│       ├── contracts/
│       │   ├── sources.py
│       │   ├── physical_events.py
│       │   ├── impact_records.py
│       │   └── provenance.py
│       ├── connectors/
│       │   ├── base.py
│       │   └── usgs/
│       ├── ingestion/
│       │   ├── fetch.py
│       │   ├── retries.py
│       │   └── retrieval_log.py
│       ├── normalization/
│       ├── validation/
│       ├── matching/
│       ├── storage/
│       ├── publishing/
│       └── query/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── contracts/
│   └── fixtures/
├── scripts/
├── .gitignore
├── .python-version
├── LICENSE
├── NOTICE
├── pyproject.toml
├── README.md
└── uv.lock
```

The repository should contain code, contracts, source metadata, tests, documentation, and small manifests. Large raw and processed datasets should live in a storage location that is appropriate for their licences and size—not in normal Git history.

---

## Local development

### Prerequisites

- Python 3.12 or a compatible version supported by the project.
- Git.
- `uv`.
- Enough local disk space for the source datasets being processed.

Install `uv` using the official instructions: https://docs.astral.sh/uv/

### Clone and install

```bash
git clone https://github.com/ YOUR-USERNAME /hazardcommons
cd hazardcommons

uv sync --all-groups
```

The clone URL above is a placeholder. Replace it with the actual repository URL.

### Run tests

```bash
uv run pytest
```

### Inspect available commands

```bash
uv run hazardcommons --help
```

### Example workflow (target interface)

The following commands describe the intended CLI. They become valid only after the corresponding commands are implemented:

```bash
# Validate source registry
uv run hazardcommons sources validate

# Retrieve a source dataset
uv run hazardcommons ingest usgs

# Validate and normalize retrieved records
uv run hazardcommons process

# Build a local Parquet dataset and manifest
uv run hazardcommons build

# Inspect source and dataset metadata
uv run hazardcommons catalog show
```

Do not document a command as available until it exists and is tested. The CLI is part of the implementation roadmap, not an assumed feature of the initial blueprint.

---

## Data pipeline

Each connector should implement a common, small interface and should be independently testable.

### 1. Retrieval

- Use documented official endpoints or permitted downloads.
- Set connection and read timeouts.
- Use bounded retries with exponential backoff and jitter.
- Respect rate limits and provider terms.
- Identify the client with an appropriate user agent where required.
- Handle pagination and provider result limits.
- Record retrieval time in UTC.
- Record HTTP status, source URL, response metadata, and checksum where appropriate.
- Do not repeatedly download unchanged large historical files when incremental retrieval is supported.
- Do not bypass authentication, access controls, or usage restrictions.

### 2. Bronze storage

Store source artifacts only when permitted. Keep original bytes unchanged.

A possible local layout:

```text
data/
└── bronze/
    └── usgs/
        └── retrieved_at=2026-01-01T00-00-00Z/
            ├── response.json
            └── retrieval.json
```

The example timestamp is illustrative, not a real retrieval.

### 3. Normalization

- Map source fields into versioned common schemas.
- Preserve the original provider identifier.
- Preserve source-specific attributes.
- Record any unit conversion.
- Do not silently infer missing fields.
- Keep original and normalized values distinguishable.
- Record the transformation version.

### 4. Validation

Validation should cover:

- Required fields and types.
- Timestamp parsing and ordering.
- Coordinate ranges.
- Domain-specific physical ranges, with source-aware exceptions.
- Allowed units and enumerations.
- Duplicate candidates.
- Nullability and missing-value rules.
- Referential integrity.
- Source-specific schema changes.

A failed validation must not cause the previous valid published dataset to be overwritten.

### 5. Publication

- Write to a temporary output location.
- Validate the completed output.
- Calculate checksums.
- Generate the manifest and data dictionary.
- Publish an immutable version.
- Update a small “latest” pointer only after the release is complete.
- Keep the previous valid release available.

This avoids exposing partially written datasets.

---

## Quality assurance and testing

Tests must verify not only that the code runs, but that it does not misrepresent the data.

### Required test categories

**Unit tests**
- Timestamp parsing.
- Unit conversions.
- Identifier normalization.
- Missing-value handling.
- Hash generation.
- Taxonomy mapping.

**Connector contract tests**
- Expected fields and data types.
- Pagination behavior.
- Empty responses.
- Error responses.
- Source schema changes.
- Rate-limit handling.

**Data integrity tests**
- Raw artifacts are not modified.
- Checksums match.
- Source identifiers remain traceable.
- Null is not converted to zero.
- Normalized output can be traced to input records.

**Integration tests**
- A small, legally usable fixture can pass through the complete pipeline.
- The output Parquet can be queried with DuckDB.
- The manifest describes the actual output.
- A failed run does not replace the last valid release.

**Reproducibility tests**
- Given the same fixtures, schema version, and pipeline version, deterministic transformations produce equivalent outputs.
- Any intentionally nondeterministic metadata (for example, retrieval timestamps) is identified separately.

### Use fixtures, not live APIs, for ordinary tests

Automated tests should not depend on a provider being online. Store small, permitted, clearly attributed fixtures for deterministic tests. Use a separate opt-in integration test for live-source checks.

### Data quality is not the same as scientific validity

A record can pass schema validation and still be incomplete, biased, uncertain, or unsuitable for a particular research question. The documentation must make this distinction clear.

---

## Publishing and distribution

### Initial publication model

The first public release should provide:

- Versioned Parquet files where redistribution is permitted.
- A machine-readable `manifest.json`.
- A source catalogue.
- A data dictionary.
- A release note describing changes.
- Checksums.
- The pipeline and schema versions used to create the release.
- Reproduction instructions.

GitHub Releases may be suitable for small or moderate release artifacts, subject to current platform limits and terms. Do not assume they are an unlimited data-hosting service.

### Manifest example

The following is an illustrative structure. Real manifests must be generated from actual published files.

```json
{
  "project": "HazardCommons",
  "release": "v0.1.0",
  "created_at": "2026-01-01T00:00:00Z",
  "pipeline_version": "git-commit-sha",
  "schema_version": "0.1.0",
  "datasets": [
    {
      "dataset_id": "physical-events",
      "path": "physical-events/year=2025/part-000.parquet",
      "format": "parquet",
      "compression": "zstd",
      "row_count": null,
      "sha256": "generated-at-build-time",
      "source_ids": ["usgs-earthquakes"],
      "license_notes": "See source-specific terms and attribution."
    }
  ]
}
```

Never publish placeholder hashes, fabricated row counts, or illustrative dates as real release metadata.

### Dataset versioning

Use immutable release identifiers. A new ingestion or transformation should produce a new version rather than silently modifying an existing release.

Version independently where necessary:

- Project release.
- Data schema.
- Pipeline.
- Individual source dataset.
- Taxonomy/reference dataset.

A source may update its data without changing the HazardCommons schema. These are different kinds of version changes and should be recorded separately.

### Optional object storage

An object-storage service such as Cloudflare R2 may be evaluated if release size or download demand exceeds what repository releases can reasonably support.

Before adoption, measure:

- Stored data volume.
- Number of requests.
- Egress and retrieval patterns.
- API operation costs.
- Backup and retention needs.
- Provider terms and current pricing.
- Whether a free allowance is sufficient.

Do not promise users “zero cost forever.” The project aims to minimize infrastructure costs and remain usable locally.

---

## Research and analytical safeguards

HazardCommons should help users ask better questions without making unsupported scientific claims.

### Separate observations, reports, estimates, and calculations

Every value should be identifiable as one of the following:

- `observed`: directly reported as an observation by a source.
- `reported`: stated in a source report, such as a situation report.
- `estimated_by_source`: explicitly identified by the source as an estimate.
- `derived`: calculated by HazardCommons from documented inputs.
- `unknown`: not available.
- `not_applicable`: field does not apply.

The exact enum can evolve, but the distinction must remain.

### Population denominators and rates

A rate such as “affected people per 10,000 residents” is a derived statistic, not a source observation.

Its documentation must identify:

- Numerator and its source.
- Population denominator and its source.
- Population reference year.
- Geographic boundary/version.
- Whether the numerator and denominator cover the same territory.
- Formula and missing-value behavior.

Do not compare rates across years or territories without considering boundary changes, population reference dates, and differences in reporting coverage.

### Climate and disaster comparisons

Climate indices, rainfall, river discharge, and disaster impacts have different temporal and spatial resolutions. Any comparison must document aggregation windows, baselines, units, and geographic coverage.

A normalization such as “loss per 100 mm above historical rainfall” must not be introduced as a universal measure without a defensible methodology and clear limitations.

### Avoid unsupported causal language

Use “associated with,” “occurred after,” or “spatially/temporally coincident” when that is all the evidence supports.

Do not claim that an event caused another event or a particular impact merely because records are close in time and space.

### No predictive or emergency claims

The initial project is descriptive and exploratory. It does not forecast hazards, calculate official warnings, or replace the work of emergency-management agencies.

---

## Security, privacy, and operational limits

- Use only public, authorized endpoints and permitted datasets.
- Do not store API keys or credentials in Git.
- Use GitHub Actions secrets only when a source legitimately requires credentials and its terms allow automated access.
- Do not collect personal data from disaster reports unless there is a clearly justified, lawful, and documented need. The default is to avoid person-level data.
- Do not publish names, phone numbers, addresses, or other identifying details of affected individuals.
- Treat downloaded files and API responses as untrusted input.
- Limit file sizes, response sizes, redirects, and processing time.
- Avoid executing downloaded content.
- Pin and review dependencies.
- Keep workflow permissions minimal.
- Do not expose local paths, secrets, or internal logs in public releases.
- Maintain backups of project metadata and release manifests.

### Resource-aware operation

The initial system should work on a normal developer computer:

- Prefer incremental downloads.
- Process one source or bounded date range at a time.
- Stream large responses where possible.
- Avoid loading entire datasets into memory unnecessarily.
- Use columnar processing and partitioning only when it improves actual workloads.
- Provide small sample datasets for quick onboarding.
- Allow users to run queries against a subset rather than downloading everything.

A local-first project still has costs: disk space, bandwidth, compute time, maintenance, and user time. These should be measured and documented.

---

## Licensing and attribution

### Code

The HazardCommons codebase is intended to use the **Apache License 2.0**. Include the full licence text in the repository's `LICENSE` file before publishing the first release.

Apache-2.0 applies to the project's code and other project materials explicitly covered by that licence. It does not automatically grant rights over third-party datasets.

### Data

**Do not apply one blanket licence to all collected or derived datasets.**

Each source may have different copyright, database rights, attribution, redistribution, and access conditions. Some data may be openly reusable; others may allow viewing or analysis but restrict redistribution or commercial use.

For every source and published dataset:

1. Identify the source's actual licence or terms.
2. Preserve required attribution.
3. Record the source URL and retrieval date.
4. Follow restrictions on redistribution and derivative works.
5. Do not imply that HazardCommons owns or relicenses third-party data.
6. If terms are unclear, publish links and permitted metadata only until clarified.

A dataset may be published under a separate licence only when the rights and terms of all included source material permit it. A CC BY 4.0 label must not be applied automatically to mixed-source data.

### Attribution example

An attribution record should contain, as applicable:

- Institution or author.
- Dataset/product title.
- Version or publication date.
- Official URL.
- Access/retrieval date.
- Licence or terms.
- Required citation text.

The project should generate citations from verified source metadata, not invent bibliographic details. APA or BibTeX export can be added later once source metadata is complete.

### Third-party trademarks and logos

Institutional names and logos remain the property of their respective owners. Their inclusion as source references does not imply endorsement, partnership, or affiliation.

---

## Contributing

Contributions are welcome, including:

- New source evaluations.
- Connector implementations.
- Schema improvements.
- Data-quality tests.
- Documentation and translations.
- Reproducible examples.
- Bug reports and research use cases.

Before contributing a connector, read `docs/SOURCE_ONBOARDING.md` and provide:

- Official source landing page.
- Exact dataset/product.
- Access method.
- Licence and terms evidence.
- Field definitions and units.
- Geographic and temporal coverage.
- Sample response or permitted fixture.
- Known limitations.
- Tests demonstrating the connector's behavior.

### Contribution principles

- Never invent, fabricate, or silently modify observations.
- Never remove provenance to make a dataset appear cleaner.
- Never merge records without retaining source links and matching evidence.
- Never claim causal relationships from proximity alone.
- Never add a source as “official” without verifying the publisher.
- Prefer small, reviewable changes.
- Document breaking schema changes.
- Include tests for data transformations.

### Reporting data issues

When reporting a suspected data issue, include the source, original record identifier or URL, retrieval date, dataset release, and a clear description. Do not post sensitive personal information from disaster reports in public issues.

---

## Governance and scientific review

HazardCommons begins as an independently maintained open-source project. It is not affiliated with or endorsed by the institutions whose data it references.

As the project grows, it should establish lightweight review practices:

- Require source and licence review before activating new connectors.
- Require tests and provenance checks for transformation changes.
- Document schema changes and migration notes.
- Record methodological decisions in Architecture Decision Records (ADRs).
- Invite domain experts to review hazard taxonomies and analytical methods.
- Publish known limitations and corrections transparently.
- Distinguish maintainer review from formal scientific peer review.

A code review is not a scientific validation. A successful pipeline run is not proof that a research conclusion is correct.

---

## Known limitations

The first versions will have important limitations:

- Coverage will depend on the sources that can be accessed and legally reused.
- Historical completeness will vary by country, institution, hazard, and period.
- Different institutions may use different event definitions and impact-counting methods.
- Reports may be revised, delayed, incomplete, or published only as documents.
- Geographic boundaries and administrative codes may change over time.
- Some records cannot be matched confidently across sources.
- Impact reports may describe different observation periods or geographic scopes.
- Free hosting and automation services have quotas and terms that can change.
- The project will not provide guaranteed uptime or emergency-grade service.

These limitations are not reasons to hide uncertainty. They are part of the dataset documentation and should be visible to users.

---

## Roadmap

The roadmap is evidence-driven. A phase is complete when its acceptance criteria are met, not merely when its code has been written.

### Phase 0 — Project foundation

- [ ] Create repository and Apache-2.0 code licence.
- [ ] Add data policy and third-party attribution policy.
- [ ] Create source registry format.
- [ ] Define schema versioning rules.
- [ ] Add contribution guide and issue templates.
- [ ] Document the architecture and scope.

**Exit criteria:** a contributor can understand what the project does, what it does not do, and how source data will be treated.

### Phase 1 — First reliable connector

- [ ] Evaluate one source and document its terms.
- [ ] Implement a bounded connector.
- [ ] Capture retrieval metadata and checksums.
- [ ] Add permitted fixtures.
- [ ] Define the first physical-event schema.
- [ ] Normalize a limited, documented dataset.
- [ ] Validate records and preserve missing values.
- [ ] Export Parquet.
- [ ] Generate a manifest and data dictionary.
- [ ] Add reproducibility instructions.

**Exit criteria:** another developer can reproduce the sample dataset locally and trace records to the source.

### Phase 2 — Ecuador pilot

- [ ] Evaluate an Ecuadorian source and its data access conditions.
- [ ] Add administrative reference data with version information.
- [ ] Preserve original geographic identifiers.
- [ ] Document boundary and code changes.
- [ ] Add a second connector only after the first is stable.
- [ ] Create source-to-canonical event links with explicit evidence.
- [ ] Publish a pilot dataset and limitations report.

**Exit criteria:** the pilot demonstrates useful cross-source discovery without hiding incompatible definitions or uncertain matches.

### Phase 3 — Research-ready data access

- [ ] Add DuckDB query examples.
- [ ] Publish documented sample queries.
- [ ] Add reproducible research notebooks or scripts.
- [ ] Add exportable citations from verified source metadata.
- [ ] Add release comparison and source-change reports.

**Exit criteria:** a student or researcher can answer a defined question and reproduce the data selection and calculations.

### Phase 4 — Optional interfaces

- [ ] Evaluate user demand for a web investigation interface.
- [ ] Add a lightweight catalogue/search experience.
- [ ] Add maps and charts only where they improve understanding.
- [ ] Evaluate MCP tools for structured, source-cited data discovery.
- [ ] Keep all core functionality usable without the interface.

**Exit criteria:** an interface solves a demonstrated user problem and does not become a substitute for data quality.

### Phase 5 — Sustainable community project

- [ ] Recruit maintainers and domain reviewers.
- [ ] Add additional countries and hazard domains.
- [ ] Review hosting and storage costs using real usage metrics.
- [ ] Establish release and support policies.
- [ ] Evaluate grants or institutional collaboration without compromising source attribution or project independence.

**Exit criteria:** growth is supported by maintainable processes, transparent costs, and community participation.

---

## A first useful demonstration

A strong first public demonstration could be intentionally modest:

> “Retrieve a documented set of earthquake records for a defined period, preserve the source references and retrieval metadata, validate the records, publish a versioned Parquet file, and show how another person can query it locally.”

The demonstration should include:

- Exact source and endpoint.
- Query parameters and time range.
- Retrieval timestamp.
- Source record identifiers.
- Field definitions and units.
- Missing-value behavior.
- Validation summary.
- Dataset checksum.
- Pipeline and schema versions.
- Reproduction commands.
- Known limitations.

This is more valuable than a large dashboard populated by data whose provenance cannot be verified.

---

## Acknowledgements

HazardCommons is made possible by the institutions, scientific organizations, researchers, and open-data communities that publish authoritative information and make reuse possible.

All source data remain attributable to their respective publishers and are subject to their own terms and licences. HazardCommons does not claim ownership of third-party observations.

---

## Final commitment

HazardCommons will prefer a small dataset that can be traced, explained, and reproduced over a large dataset that cannot.

It will prefer an honest `NULL` over an invented number, an explicit limitation over an unsupported claim, and a link to the original institution over an implication that the data originated here.

**The goal is not to collect the most data. The goal is to make trustworthy data easier for people to find, understand, verify, and reuse.**
