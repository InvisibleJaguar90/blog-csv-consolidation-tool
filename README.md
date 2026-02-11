# Blog CSV Consolidation Tool

A deterministic Python tool that consolidates two blog prospect CSV datasets into a single master CSV with standardized schema and no duplicates.

## Overview

This tool merges:
- **v1_airtable.csv** (47 curated rows) - Clean, manually curated data with outreach tracking
- **v2_google.csv** (172 discovery rows) - Automated discovery data with evidence snippets

Into a single **master.csv** with:
- 99 unique domains (deduplicated by effective domain)
- 12 standardized columns
- Deterministic output (identical runs produce identical results)

## Installation

Requires Python 3.8+. No external dependencies needed (uses only Python standard library).

```bash
cd blog-csv-consolidation-tool
python --version  # Verify Python 3.8+
```

## Usage

### Basic Usage (Default Paths)

```bash
python -m src.consolidate
```

This will:
1. Read `input/v1_airtable.csv`
2. Read `input/v2_google.csv`
3. Write consolidated output to `output/master.csv`

### Custom Paths

```bash
python -m src.consolidate \
  --input-v1 path/to/v1.csv \
  --input-v2 path/to/v2.csv \
  --output path/to/output.csv
```

### Verbose Mode

```bash
python -m src.consolidate --verbose
```

## Output Schema

The consolidated master CSV contains 12 columns:

1. **domain_key** - Normalized domain for deduplication (e.g., "dezeen.com")
2. **platform_name** - Site name (prefers v1's curated name)
3. **main_url** - Primary site URL
4. **pitch_or_contact_url** - Submission/contact pages (semicolon-separated, max 3)
5. **contact_email_or_form** - Email addresses or contact form URLs
6. **audience_niche** - Content category (from v1 only)
7. **accepts_sponsored** - yes/no/unknown
8. **accepts_guest_content** - yes/no/unknown
9. **outreach_status** - Pipeline state (from v1 only)
10. **outreach_date_first** - First contact date (from v1 only)
11. **outreach_date_last** - Most recent contact date (from v1 only)
12. **internal_notes** - Merged notes and evidence

## How It Works

### 1. Domain Normalization

URLs and emails are normalized to canonical domain keys:
- `https://www.dezeen.com/submit-a-story/` → `dezeen.com`
- `editor@ecoideaz.com` → `ecoideaz.com`

### 2. Deduplication

Rows are grouped by `domain_key`, merging all v1 and v2 data for the same domain.

### 3. Merge Precedence Rules

When v1 and v2 both have data for the same domain:

| Column | Rule |
|--------|------|
| Curated fields (platform_name, audience_niche, status, dates) | **v1 only** |
| Multi-value fields (URLs, emails) | **v1 first**, union with v2 (max 3) |
| Inferred fields (accepts_guest_content, accepts_sponsored) | **v1 first**, v2 if v1 is "unknown" |
| Notes | **Concatenate**: v1 notes + v2 evidence |

**Key Principle:** Never overwrite v1's curated data with v2's inferred values.

### 4. Validation

Before output:
- No duplicate domain_keys
- Every row has at least one URL
- Enum fields contain valid values
- Output sorted alphabetically by domain_key

## Results

From your data:
- **99 unique domains** in master.csv
- **45 from v1 only** (all v1 data preserved)
- **52 from v2 only** (new discoveries)
- **2 overlapping domains** (merged with v1 priority)

## Verification

Verify the output:

```bash
# Check row count (expect 99 rows + 1 header)
wc -l output/master.csv

# Check no duplicates (should be empty)
cut -d',' -f1 output/master.csv | tail -n +2 | sort | uniq -d

# Check column count (should be 12)
head -1 output/master.csv | tr ',' '\n' | wc -l

# Verify determinism (run twice, compare)
python -m src.consolidate
cp output/master.csv output/master_run1.csv
python -m src.consolidate
diff output/master.csv output/master_run1.csv  # Should be identical

# Check alphabetical sort
cut -d',' -f1 output/master.csv | tail -n +2 > /tmp/actual.txt
cut -d',' -f1 output/master.csv | tail -n +2 | sort > /tmp/expected.txt
diff /tmp/actual.txt /tmp/expected.txt  # Should be identical
```

## Project Structure

```
blog-csv-consolidation-tool/
├── input/
│   ├── v1_airtable.csv          (47 rows)
│   └── v2_google.csv            (172 rows)
├── output/
│   └── master.csv               (99 unique domains)
├── src/
│   ├── __init__.py
│   ├── consolidate.py           (main CLI entry point)
│   ├── loader.py                (CSV parsing with UTF-8 BOM handling)
│   ├── normalizer.py            (URL/domain normalization)
│   ├── merger.py                (merge logic for all 12 columns)
│   ├── validator.py             (validation checks)
│   ├── writer.py                (CSV output with stable sort)
│   └── mappings.py              (column mappings, enum definitions)
├── tests/                        (test suite - future)
├── PRD (1).md                    (requirements)
├── ARCHITECTURE.md               (technical design)
├── TASKS.md                      (project tracking)
├── CLAUDE.md                     (operating guide)
└── README.md                     (this file)
```

## Design Principles

1. **Deterministic**: No network calls, no randomness, no timestamps
2. **v1 Priority**: Curated v1 data always takes precedence
3. **Evidence Preservation**: v2 discovery evidence augments, never overwrites
4. **Stable Output**: Identical inputs always produce identical outputs
5. **Pure Transformation**: No external dependencies, no side effects

## Example Output

Sample row (Dezeen - overlapping domain):

```csv
domain_key: dezeen.com
platform_name: Dezeen
main_url: https://dezeen.com
pitch_or_contact_url: https://www.dezeen.com/submit-a-story/; https://10.10.115.38/submit-a-story/
contact_email_or_form: edificio@1x.jpg; edificio@2x.jpg
audience_niche: Modern Architecture
accepts_sponsored: no
accepts_guest_content: yes
outreach_status: Discovered
outreach_date_first:
outreach_date_last:
internal_notes: Has write-for-us page (+40); Has 15 unique authors (+20); Has sponsor/media kit page (+15) | Discovered via: manual. Evidence: The world's most influential architecture, interiors and design magazine
```

## Troubleshooting

### FileNotFoundError
- Verify input CSV files exist in `input/` folder
- Or specify custom paths with `--input-v1` and `--input-v2`

### Validation Errors
- Check for duplicate domain_keys in input CSVs
- Verify all rows have at least one URL or email

### Encoding Issues
- Tool uses UTF-8 encoding with BOM handling
- If CSVs have different encoding, convert to UTF-8 first

## License

Internal tool for Nestron blog outreach consolidation.
