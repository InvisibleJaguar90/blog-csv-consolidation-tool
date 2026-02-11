# Blog CSV Consolidation Tool

## 1. Project Overview

The **Blog CSV Consolidation Tool** is a deterministic, local CLI
utility that consolidates two prospect datasets into a single clean,
structured master CSV.

Inputs: - Tool v1 export (\~40 rows) from Airtable (clean, curated) -
Tool v2 export (100+ rows) from Google Sheets (messier, discovery-heavy)

Output: - A single master CSV with a standardized 12-column schema -
Deduplicated by effective domain - Deterministic, bounded, and
reproducible - No web discovery or external API calls

Project root folder:

blog-csv-consolidation-tool/
│
├── input/
│   ├── v1_airtable.csv
│   └── v2_google.csv
│
├── output/
│   └── master.csv
│
├── sample-data/        (optional but recommended)
├── src/
├── tests/
│
├── PRD.md
├── ARCHITECTURE.md
├── TASKS.md
└── CLAUDE.md

------------------------------------------------------------------------

## 2. Purpose

This tool exists to:

-   Normalize two separate prospect datasets
-   Deduplicate by effective domain
-   Merge overlapping rows using explicit precedence rules
-   Remove low-signal and redundant columns
-   Preserve key discovery evidence
-   Create a stable master database that future tools can build upon

It is not responsible for: - Scraping - Website analysis -
Classification heuristics - Outreach strategy generation - Scoring logic

------------------------------------------------------------------------

## 3. Scope Boundaries

### In Scope

-   Accept two CSV file paths as input
-   Normalize URLs and domains
-   Extract and compute effective domain (domain_key)
-   Deduplicate by domain_key
-   Merge rows with deterministic rules
-   Preserve evidence and contact information
-   Produce a clean master CSV
-   Enforce acceptance constraints

### Out of Scope

-   Any web crawling
-   Any HTTP requests
-   Any dynamic enrichment
-   Any inference of sponsorship or guest status
-   Any scoring or ranking logic

------------------------------------------------------------------------

## 4. Output Schema (12 Columns)

1.  domain_key
2.  platform_name
3.  main_url
4.  pitch_or_contact_url
5.  contact_email_or_form
6.  audience_niche
7.  accepts_sponsored
8.  accepts_guest_content
9.  outreach_status
10. outreach_date_first
11. outreach_date_last
12. internal_notes

------------------------------------------------------------------------

## 5. Acceptance Criteria

-   No duplicate domain_key in output
-   Every row must contain at least one valid URL
-   Deterministic output for identical inputs
-   Stable sort by domain_key
-   No network access during execution
