# Blog CSV Consolidation Tool Architecture

Project: Blog CSV Consolidation Tool\
Root: `blog-csv-consolidation-tool`

------------------------------------------------------------------------

## 1. System Overview

The Blog CSV Consolidation Tool is a deterministic local CLI utility
that merges two prospect CSV exports into one clean master CSV.

It performs:

-   Parsing
-   URL normalization
-   Effective domain extraction
-   Deduplication
-   Deterministic merge
-   Validation
-   CSV output

It does **not** perform:

-   Web scraping
-   HTTP requests
-   Classification logic
-   Scoring
-   Inference
-   Enrichment

------------------------------------------------------------------------

### High-Level Flow

CSV v1 → Parse\
CSV v2 → Parse\
Normalize URLs\
Compute domain_key\
Group rows by domain_key\
Merge with precedence rules\
Validate constraints\
Write master CSV

All steps must be deterministic and reproducible.

------------------------------------------------------------------------

## 2. Project Directory Layout

The project uses the following structure:

blog-csv-consolidation-tool/ │ ├── input/ │ ├── v1_airtable.csv │ └──
v2_google.csv │ ├── output/ │ └── master.csv │ ├── sample-data/ ├── src/
├── tests/ │ ├── PRD.md ├── ARCHITECTURE.md ├── TASKS.md └── CLAUDE.md

------------------------------------------------------------------------

### Folder Roles

/input\
- Contains raw source CSVs.\
- Must not be modified by the tool.

/output\
- Contains generated master CSV.

/sample-data\
- Optional small CSV fixtures for testing.\
- Not used in production runs.

/src\
- Core logic and merge functions.

/tests\
- Deterministic tests using sample-data.

------------------------------------------------------------------------

## 3. CLI Interface

The tool must accept:

--input-v1 `<path>`{=html}\
--input-v2 `<path>`{=html}\
--output `<path>`{=html}

Default paths (if omitted):

-   input/v1_airtable.csv
-   input/v2_google.csv
-   output/master.csv

The tool must fail clearly if input files are missing.

------------------------------------------------------------------------

## 4. Core Components

### CSV Loader

-   Reads CSV safely
-   Normalizes headers
-   Trims whitespace

### Domain Normalizer

-   Lowercase host
-   Remove protocol
-   Remove `www`
-   Strip query parameters
-   Extract effective domain

Produces `domain_key` used for deduplication.

------------------------------------------------------------------------

### Entity Grouper

-   Groups rows by `domain_key`
-   Combines v1 and v2 rows under same key

------------------------------------------------------------------------

### Merge Logic

Rules:

-   Prefer v1 curated fields.
-   Augment with v2 evidence fields.
-   Never overwrite non-empty v1 with empty v2.
-   Multi-value fields → union of unique values.
-   Maintain stable ordering.

All merges must be deterministic.

------------------------------------------------------------------------

### Validation

Before writing output:

-   No duplicate `domain_key`
-   Each row has at least one URL
-   Enum fields contain valid values
-   Output sorted by `domain_key`

------------------------------------------------------------------------

### Output Writer

-   Writes exactly 12 columns in fixed order.
-   UTF-8 encoding.
-   Stable ordering.

------------------------------------------------------------------------

## 5. Determinism Requirements

The tool must:

-   Make no network calls
-   Use no randomness
-   Inject no timestamps
-   Produce identical output for identical inputs

This tool creates the stable base dataset for future scoring and
outreach systems.
