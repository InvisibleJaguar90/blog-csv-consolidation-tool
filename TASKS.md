# Blog CSV Consolidation Tool Task List

## Phase 1 -- Setup

1.  Create project folder: blog-csv-consolidation-tool
2.  Initialize environment
3.  Create src, tests, sample-data folders

## Phase 2 -- Core Logic

4.  Implement CLI argument parsing
5.  Implement CSV loader
6.  Implement domain normalization utility
7.  Implement effective domain extraction

## Phase 3 -- Aggregation

8.  Compute domain_key
9.  Group rows by domain_key
10. Define AggregatedEntity structure

## Phase 4 -- Merge Logic

11. Implement curated field precedence rules
12. Implement union logic for multi-value fields
13. Normalize enum fields
14. Enforce deterministic ordering

## Phase 5 -- Validation & Output

15. Enforce uniqueness of domain_key
16. Enforce URL presence rule
17. Implement stable sorting
18. Implement CSV writer
19. Create fixture tests

Completion = All acceptance criteria satisfied.
