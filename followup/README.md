# Follow-up experiments

This directory holds the data of the follow-up experiments in the CanyonBench-Trace paper:
fixed-footprint coarsening, verified removal of the mapped road, a cell-free prompt, camera-like
optical blur, a blur test on road-free images, and road sites from new biomes. It contains the
image-set manifests, every model response, the reference detectors' outputs, the analysis
results the paper quotes, and the few images needed to redraw the figures. The blinded human
audit of the follow-up images is in `../audit/`.

The code that produced these files is in the `experiments/` directory of the code repository;
`experiments/README.md` there maps every table, figure and number of the paper to a script and
to the files below. Paper references use the section titles and the LaTeX labels of the paper
source (for example `tab:removal`).

## Layout

```
followup/
  manifests/        image-set manifests (one JSON list per set)
    regions/        new-biome sites: query manifest, rendered views, acquisition records
  predictions/      one JSONL file per experiment and model (row schema below)
    core/           coarsening and removal, registered prompts
    plain_prompt/   cell-free prompt
    optical_blur/   coarsening with a camera-like point spread
    context_blur/   blur test on the audit-clean road-free images
    regions/        new-biome removal sets
  reference/        in-domain U-Net, per-site widths, matched filter on the optical-blur set,
                    hand-measured road widths
  masks/            road masks of the 16 follow-up road sites, every view
  analysis/         analysis outputs, one JSON per script in experiments/analysis/
  figure_inputs/    images used only to draw figures
```

What is not here: the rendered image sets themselves (about 1.6 GB: every coarsened, edited and
blurred image), and the renders and masks of the new-biome sites. They are regenerated from the
rendered benchmark with the scripts in `experiments/followup/`, which write the same manifests.

## Conventions

* **Sites and views.** `site_id` is `site_NNNN` (16 road sites in the removal set, 120 sites in
  the coarsening set; new-biome sites are `site_92NN` and `site_94NN`). `view_id` is
  `view_a{3,8,16,24}km_{nadir,oblique}` for the four rendered altitudes and two geometries, with
  the suffix `_degraded` for the views that carry the balloon-calibrated degradation. Degraded
  views share the clean view's road mask.
* **Groups and splits.** In the coarsening and removal rows, `group` is the main set's
  geographic group (`flight_corridor`, `regional_ood`, `cross_biome`) and `split` its
  development, validation or test split. In the blur-test rows and in `../audit/key.csv`,
  `group` is the audit group (`A_removed_24km`, `B_removed_3-8km`,
  `C_unedited_undetectable_24km`, `D_roadfree_3km`, `E_decoy_unedited_road`).
* **Image paths.** `image` is relative to the root of the image set the generating script wrote
  (for example `removal/site_0110/view_a24km_nadir/rm3.png`). It also enters the row `key`, so it
  is kept exactly as queried.
* **Matched filter.** `mf_z` in the manifests is the paper's location-informed matched filter
  with its original 2-6 px reference ring. Every analysis after the removal checks uses the
  5-10 px ring instead (outside the 3 px edited band); those values are `outer_z` in
  `analysis/removal_checks.json`, keyed `site|view|condition`. A road is "detectable" when
  |z| > 3.
* **Apparent width.** `true_width_m` is the site's road (or water, or field) width recovered
  with the paper's estimator on the 3 km nadir mask mapped back onto the 2 m working grid;
  `w_app_px` (removal) and `w_app_eff_px` (coarsening) are that width divided by the view's
  ground sample distance. Bands: resolved >= 2 px, marginal 1-2 px, sub-pixel < 1 px.

## Model responses (`predictions/`)

Each file holds one JSON object per query; files are named after the model ID with `/`
replaced by `_`. The models are `openai/gpt-5.6-sol`, `anthropic/claude-opus-5`,
`google/gemini-3.1-pro-preview`, `qwen/qwen3.8-max-0902` and `qwen/qwen3-vl-235b-a22b-instruct`
(queried through an OpenAI-compatible API on 13-14 November 2026, with the paper's 4096-token
budget) and `qwen/qwen3-vl-8b-instruct` (self-served with vLLM 0.28 in bfloat16, output capped at
512 tokens). Every query uses the frozen protocol: 6 x 6 grid, at most 6 evidence cells, the image
thumbnailed to 768 px and sent as JPEG at quality 90, temperature 0, a strict JSON schema, and
up to three re-queries on a malformed response.

The files hold 10,298 rows for the paper's 10,296 queries. The difference is two rows in
`optical_blur/qwen_qwen3.8-max-0902.jsonl` whose re-queries were cut off by the run's cost cap
(`error` ends in `max-cost cap reached`); the paper's query table counts 158 queries for that
run and leaves them out. They are kept here so the record is complete.

Fields present in every row:

| field | meaning |
|---|---|
| `key` | first 24 hex digits of the SHA-256 of model, prompt ID and image joined by vertical bars; used to resume a run |
| `model` | model ID |
| `prompt_id` | `neutral_presence_v4` (registered neutral prompt), `uncertainty_aware_v4` (registered abstention-licensing prompt) or `plain_presence_v1` (cell-free prompt) |
| `set` | `sweep` (coarsening), `removal`, `psf` (optical blur) or `context` (blur test) |
| `image` | queried image, relative to the image-set root |
| `site_id`, `view_id` | site and view the image was derived from |
| `group` | geographic group, or the audit group for `context` rows |
| `target_class` | class the prompt asks about: `road`, `water` or `field` |
| `present` | whether the class is present in the image according to the map sources |
| `answer` | `yes`, `no` or `abstain`; null on a format failure |
| `confidence` | integer 0-100; null on a format failure |
| `evidence_cells` | cited cells as `"row,column"` strings, zero-indexed as the prompt asks; null on a format failure |
| `format_failure` | true when no attempt produced a response that passes the schema and the protocol checks |
| `attempts` | requests made (1 to 4) |
| `error` | the errors of the failed attempts, joined by vertical bars; null when the response parsed |
| `raw` | the model's last raw response text |
| `latency_s` | wall time for the query, seconds |
| `cost_usd` | cost reported by the API; 0 for the self-served model, and absent from its `core/` rows |

Rows also copy the manifest fields of the queried image:

* `sweep` and `psf` rows: `split`, `k` (block size: the image is averaged over k x k pixels),
  `gsd_eff_m` (effective ground sample distance, m/px), `true_width_m`, `w_app_eff_px`.
* `removal` rows: `split`, `variant` (`clean` or `degraded`), `condition` (`orig` unedited,
  `rm1` and `rm3` road removed with the mask dilated by 1 and 3 px, `ctl1` the same edit on the
  1 px region moved off the road), `gsd_m`, `true_width_m`, `w_app_px`, `mf_z`; for edited
  images also `donor_offset` (offset in px of the off-road patch that supplied the texture),
  `donor_on_road_fraction` (share of donor pixels on a mapped road), `region_fraction` (share of
  the image edited) and, for controls, `control_road_overlap` (share of the moved region on a
  mapped road). New-biome rows add `region_id`.
* `context` rows: `image_id` (audit image ID), `condition` (`asis`, `erase_cited`,
  `erase_control`), `n_cells` (cells blurred) and `cells` (the blurred cells).

| directory | files | rows |
|---|---|---|
| `core/` | 6 models | 720 per proprietary model (716 for Qwen3.8-Max), 1320 for Qwen3-VL-235B, 3520 for Qwen3-VL-8B |
| `plain_prompt/` | 4 models (not Qwen3.8-Max, not Qwen3-VL-8B) | 104 each |
| `optical_blur/` | 6 models | 160 each |
| `context_blur/` | 6 models | 111 each |
| `regions/` | 6 models | 96 each (60 for Qwen3.8-Max) |

## Experiments

### Fixed-footprint coarsening

Tests whether answers track resolution when the scene content is held fixed. Each site's clean
3 km view is averaged over k x k pixel blocks (k = 1, 2, 4, ..., 128), rounded to 8 bits and
redisplayed at 1024 px, so roads, water and fields fall below one effective pixel on the same
ground footprint. The proprietary models ran the 120 nadir scenes at k = 1, 8, 32; Qwen3-VL-235B
at all eight k; Qwen3-VL-8B at all eight k on the nadir and oblique views (240 views) under the
neutral prompt and on the nadir views under the abstention-licensing prompt.

Paper: Sec. Results (RQ2), Table `tab:sweep`, Fig. `fig:results` (b); App. Follow-Up Experiments
in Detail, Table `tab:sweepfull`, Fig. `fig:sweep`; App. Roads Only, by Class, and at the Site
Level, Table `tab:classwidth`.

Files: `manifests/sweep.json` (960 images: 120 sites x 8 k), `manifests/sweep_oblique.json`
(960), `predictions/core/` (rows with `set` = `sweep`), `analysis/qwen8b_summary.json`,
`analysis/model_summary.json`, `analysis/bands_indexing_context.json` (`sweep_class`,
`sweep_width`), `reference/analytic_width.json`.

### Verified removal of the mapped road

Tests whether a "yes" depends on the mapped road. All 160 road views of the 16 follow-up road
sites are edited: the road mask is dilated by 1 or 3 px, filled by Telea inpainting, and given
back high-frequency texture from a nearby off-road patch, with no feathering; a control applies
the same edit to the 1 px region moved off the road. The matched filter verifies each edit.

Paper: Sec. Results (RQ1), Fig. `fig:removal`, Fig. `fig:headline`, Table `tab:removal`; App.
Follow-Up Experiments in Detail, Table `tab:removalfull`, Fig. `fig:revgallery`.

Files: `manifests/removal.json` (640 images: 160 views x 4 conditions), `predictions/core/`
(rows with `set` = `removal`), `masks/`, `reference/unet.json`, `analysis/removal_checks.json`,
`analysis/verified_removal.json`, `analysis/guard_operating_points.json`,
`analysis/guards_and_localization.json`, `analysis/model_summary.json`,
`analysis/qwen8b_summary.json`.

### In-domain U-Net reference

A small U-Net retrained with the paper's recipe on a site-disjoint half of the road sites and
scored on the held-out half: its threshold, its rates on the original bands, and its score and
decision for every held-out coarsened and removal image.

Paper: App. The In-Domain Road Detector; App. Follow-Up Experiments in Detail, "U-Net retrain".

Files: `reference/unet.json` (`tau`, `train_ba`, `train`, `eval_sites`, `orig_<band>`,
`orig_balanced_acc`, `sweep` and `removal` lists with `score` and `yes`).

### Cell-free prompt

Tests whether asking for evidence cells drives the "yes". Three conditions are asked again with a
prompt that requests only an answer and a confidence: the 40 unedited 24 km road views, the
same views after removal, and the 24 road-free 3 km scenes.

Paper: Sec. Results (RQ1), "The pointing moves"; App. Follow-Up Experiments in Detail, "A
cell-free prompt".

Files: `predictions/plain_prompt/`, `analysis/plain_prompt.json`.

### Camera-like optical blur

Tests whether block averaging (an ideal detector) drives the coarsening result. The 40 road and
40 water 3 km nadir scenes are blurred with a Gaussian point spread whose MTF is 0.3 at the
coarse grid's Nyquist frequency, then block-averaged at k = 8 and 32.

Paper: App. Roads Only, by Class, and at the Site Level, "Camera-like blur", Table `tab:psf`.

Files: `manifests/optical_blur.json` (240 images, k = 1, 8, 32; k = 1 was not queried),
`predictions/optical_blur/`, `reference/optical_blur_matched_filter.json` (5-10 px ring z of
each road scene, keyed `site|k`), `analysis/optical_blur.json`.

### Blur test on road-free images

Tests whether a "yes" on an image both auditors judge road-free rests on the features the models
cite. For each of the 41 audit-clean images, the cells the four proprietary models cited are
blurred, and as a control the same number of uncited cells nearest the image centre; the
unedited image is queried again alongside.

Paper: Sec. What the Answers Rest On; App. What the Models Cite on Road-Free Images, Table
`tab:blurtest`.

Files: `manifests/context_blur.json` (111 images: 41 unedited, 35 x 2 edited),
`predictions/context_blur/`, `analysis/context_blur.json`.

### New-biome sites

Tests the removal result outside the drylands. Road candidates in four humid or forested
regions went through the benchmark's discovery, acquisition, gates and rendering; five sites
passed (one in Louisiana, four in the Georgia Piedmont) and were edited as above.

Paper: Table `tab:regions`; App. New-Biome Sites.

Files: `manifests/regions/query.json` (96 queried images), `query_batch1.json` (the first
query batch, three sites; a subset of `query.json`), `index.json` (the 40 rendered views with
coordinates, widths and paths), `<region>_removal.json` (removal manifests per region; empty for
Iowa), `<region>_acquisition.json` (every candidate tried: location, gate outcome and reasons,
or the acquisition error; tracebacks are omitted), `predictions/regions/`,
`analysis/model_summary.json` (`regions`), `analysis/verified_removal.json`
(`regions_subpixel_orig_z`).

### Guards, cell indexing, and cited context

Analyses of the predictions above: whether confidence or the overlap of cited cells with the
road map can flag unsupported "yes" answers (AUROC, fixed operating points, paired before/after
evaluation), which grid indexing each model follows, the chain shape of cited cells, and whether
cited cells on road-free images are line-like.

Paper: Sec. Checking Spatial Claims with Geometry, Table `tab:guardpairs`; App. Follow-Up
Experiments in Detail, Tables `tab:guards` and `tab:guardpairsfull`; App. Cell Indexing, Table
`tab:indexing`; App. What the Models Cite on Road-Free Images.

Files: `analysis/guard_operating_points.json`, `analysis/guards_and_localization.json`,
`analysis/paired_guards.json`, `analysis/audit_graded_guards.json`,
`analysis/bands_indexing_context.json` (`indexing`, `context_lines`),
`analysis/fitted_indexing.json`, `analysis/mainrun_qwen8b_indexing.json` (main-run Qwen3-VL-8B
apF1 under both readings).

### Measured road widths

Road widths read by hand on 0.6 m NAIP crops at the segment the matched filter scores.

Paper: App. Measured Road Widths, Fig. `fig:widths`.

Files: `reference/road_widths_measured.json` (method, `width_m` per site, notes),
`reference/road_width_naip_items.json` (the NAIP item of each crop).

## Analysis outputs (`analysis/`)

| file | script (`experiments/analysis/`) |
|---|---|
| `qwen8b_summary.json` | `summarize_qwen8b.py` |
| `model_summary.json` | `summarize_models.py` |
| `removal_checks.json` | `removal_checks.py` (needs the rendered sets) |
| `guard_operating_points.json` | `guard_operating_points.py` |
| `guards_and_localization.json` | `guards_and_localization.py` |
| `verified_removal.json` | `verified_removal.py` |
| `audit_graded_guards.json` | `audit_graded_guards.py` |
| `paired_guards.json` | `paired_guards.py` |
| `bands_indexing_context.json` | `bands_indexing_context.py` |
| `fitted_indexing.json` | `fitted_indexing.py` |
| `context_blur.json` | `context_blur_analysis.py` |
| `optical_blur.json` | `optical_blur_analysis.py` |
| `plain_prompt.json` | `plain_prompt_summary.py` |
| `mainrun_qwen8b_indexing.json` | `mainrun_qwen8b_indexing.py` (needs the main-run outputs) |

## Figure inputs (`figure_inputs/`)

| directory | contents | paper figure |
|---|---|---|
| `removal/` | unedited, +1 px and +3 px removal of four views (sites 0110, 0115, 0206, 0598) | Fig. `fig:removal`, App. Fig. `fig:revgallery` |
| `sweep/site_0115/` | site 0115's 3 km nadir view at k = 1, 4, 8, 32, 128 | App. Fig. `fig:revgallery` (a) |
| `site_0115/` | the four nadir renders of site 0115 with road masks, cameras, view manifests, the site's source manifest and gate results | App. Fig. `fig:pipeline` |
| `subpixel_gallery/` | four 24 km nadir views (sites 0026, 0111, 0587, 0597; `g0`, `g2`, `g4`, `g6`), their magnified insets (`g1`, `g3`, `g5`, `g7`), and a rendering of the full panel kept as a visual reference (`gold-1.png`) | App. Fig. `fig:gallery` |
