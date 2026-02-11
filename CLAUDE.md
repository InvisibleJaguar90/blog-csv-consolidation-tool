# Claude Code Operating Guide

Project: Blog CSV Consolidation Tool Root: blog-csv-consolidation-tool

## Role of Claude Code

Claude Code must:

-   Implement the deterministic consolidation tool
-   Enforce schema correctness
-   Maintain strict adherence to PRD and Architecture

Claude must not:

-   Add scraping
-   Add enrichment logic
-   Modify schema without explicit instruction

------------------------------------------------------------------------

## Per-Task Workflow

1.  Plan -- Review PRD and ARCHITECTURE
2.  Implement -- Minimal deterministic code
3.  Verify -- Confirm acceptance criteria
4.  Update -- Keep TASKS.md current

------------------------------------------------------------------------

## Engineering Constraints

-   No network calls
-   No randomness
-   No hidden state
-   Pure deterministic transformations

Master CSV is the only deliverable.
