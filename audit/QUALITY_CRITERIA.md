# Audit quality criteria (written 2026-11-16, before any group-level result was looked at)

An auditor's sheet is used only if all hold; otherwise it is excluded and the exclusion is reported.
Exclusion depends on annotation quality only, never on what the answers imply for the paper.

1. Completion: both questions answered (yes/no/unsure) on >= 95% of the 128 rows.
2. Decoy check: on group E (10 unedited views whose road the matched filter detects at |z| > 5),
   Q1 = "yes" on >= 8 of 10.
3. Not degenerate: neither question has a single answer on > 95% of rows across all 128 images.
4. Integrity: image IDs and order in the sheet unchanged from the issued workbook.

Reported regardless: per-group "visible" rates with site-cluster intervals, Cohen's kappa between
auditors, and the share of "unsure".
