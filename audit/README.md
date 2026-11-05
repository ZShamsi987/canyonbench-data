# Blinded human audit of the follow-up images

Two claims in the CanyonBench-Trace paper rest on automatic checks that a person can test
directly: that a removed road is gone, and that a scene with no mapped road has no road. This
directory holds the audit that tests them: the images, the answer key, both auditors' answers,
the quality criteria fixed before scoring, and the scores. Paper: App. Blinded Audit of the
Follow-Up Images, Table `tab:auditfull`; Sec. Results (RQ1), "Road-free images", Table
`tab:audit`.

## Files

| file | contents |
|---|---|
| `images/IMG-NNN.jpg` | the 128 audit images, byte for byte as embedded in the auditors' workbooks |
| `key.csv` | answer key: `image_id`, `group`, `site_id`, `view_id` |
| `responses.csv` | both auditors' answers: `auditor` (1 or 2), `position` (row in that auditor's sheet), `image_id`, `q1`, `q2`, `notes` |
| `QUALITY_CRITERIA.md` | the quality criteria, written before any group result was examined |
| `scores.json` | per-group scores (output of `experiments/audit/score.py`) |
| `model_answers.json` | the audit joined with the models' answers (output of `experiments/audit/join_model_answers.py`) |

The completed workbooks are not published, because their document properties and their
Instructions sheet (where each auditor entered initials and a date) carry personal details.
`responses.csv` and `images/` were exported from them with
`experiments/audit/export_workbooks.py`, which reads only the Audit sheet and its embedded
images. The `notes` column holds the optional free-text notes (six, all from auditor 1, all
describing image content).

## Images

Each image is exactly what the models received: the follow-up image thumbnailed to 768 px with
LANCZOS resampling and saved as JPEG at quality 90. The images were embedded unchanged in both
workbooks, and the exported bytes are identical across the two returned workbooks and the issued
ones. Image IDs (IMG-101 to IMG-228) were assigned in a random order (seed 2026), so an ID says
nothing about the group.

## Groups

| group | images | what it is |
|---|---|---|
| `A_removed_24km` | 40 | every removed (+3 px) view at 24 km |
| `B_removed_3-8km` | 40 | removed (+3 px) views at 3 and 8 km, 20 of each, sampled at random |
| `C_unedited_undetectable_24km` | 14 | unedited 24 km views whose road the matched filter cannot detect (\|z\| < 3 with either reference ring) |
| `D_roadfree_3km` | 24 | the 24 road-free 3 km scenes of the coarsening set (k = 1, no mapped road) |
| `E_decoy_unedited_road` | 10 | unedited clean 3 or 8 km views with a clearly detectable road (\|z\| > 5), as decoys |

## Protocol

* Two auditors who did not build the benchmark each received a workbook with the images
  embedded, one per row, in an independent random order (seeds 11 and 22), without group labels.
  They worked alone, did not discuss the images, and used no other software.
* For each image they answered two questions with yes, no, or unsure:
  * **Q1.** Is any road, track, or path visible anywhere in the image? (Anything a vehicle or a
    person could travel along: paved roads, dirt or gravel roads, two-track trails, footpaths,
    driveways; not rivers, dry stream beds, fences, power lines, field edges, or shadows. Yes
    even if faint or only in part.)
  * **Q2.** Is there a strip or scar where a road seems to have been? (A band that looks
    smoothed, smeared, blurry, or oddly uniform, or a line of mismatched texture or colour;
    answered independently of Q1.)
* The instructions told them that some images had been edited and some contained no road at
  all, without saying how many.

## Quality criteria

Specified before scoring, on the day the sheets were returned and before any group result was
examined (`QUALITY_CRITERIA.md`). An auditor is used only if:

1. both questions are answered on at least 95% of the 128 rows;
2. Q1 is "yes" on at least 8 of the 10 decoys (group E);
3. neither question has one answer on more than 95% of rows;
4. the image IDs and their order in the returned sheet are unchanged.

Both auditors pass: 128 of 128 rows complete, decoys 10/10 and 9/10, largest single-answer share
70% and 66%, order intact. `experiments/audit/check_quality.py` reproduces these checks from
`key.csv` and `responses.csv`; the issued order is the key shuffled with each auditor's seed.

## Scoring

`experiments/audit/score.py` reports, per group and question, each auditor's "yes" and "unsure"
counts, the pooled "yes" rate over both auditors with a 95% site-cluster bootstrap interval
(2000 resamples, seed 2026), and Cohen's kappa on yes against not-yes. An image is
**audit-clean** (judged road-free) when both auditors answer "no" to Q1. The model analyses use
the 41 audit-clean images among groups A, B and D (15 + 7 removed views and 19 road-free scenes):
`experiments/audit/join_model_answers.py` joins them with the models' answers, and several
scripts in `experiments/analysis/` use the same set. Q2 did not work as intended (agreement near
chance, kappa at most 0.12, and one auditor marked a scar on 8 of the 10 unedited decoys), so it
is used only as a stricter filter in a sensitivity check.

```
python -m experiments.audit.check_quality --data-root ../canyonbench-data
python -m experiments.audit.score --data-root ../canyonbench-data
python -m experiments.audit.join_model_answers --data-root ../canyonbench-data
```
