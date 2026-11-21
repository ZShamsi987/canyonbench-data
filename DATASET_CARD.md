# Dataset card: CanyonBench-Trace data

This card follows the structure of *Datasheets for Datasets* (Gebru et al.). It covers
the files in this repository. The benchmark generator itself is in the
[code repository](https://github.com/ZShamsi987/canyonbench).

## Motivation

**Why was it created?** To test whether vision-language models (VLMs) answer questions
about aerial imagery from the visual evidence, and to make that testable by controlling the
evidence. Every benchmark view is rendered from an orthophoto together with its map layers
through one shared transform, so a feature's apparent width is known from camera geometry,
and the feature can be thinned, removed exactly where the map puts it, or replaced.

**Who created it, and who funded it?** Students at South Brunswick High School and the
SBHS Aerospace Club (Monmouth Junction, New Jersey). The team was one of the winners of
NASA's TechRise Student Challenge; NASA support covered the payload, its high-altitude
balloon flight, and the compute and model access used for the paper.

## Composition

| Part | What it is | Size |
|:--|:--|:--|
| `followup/` | The paper's six follow-up experiments: image-set manifests, every model answer, matched-filter and U-Net references, road masks, analysis outputs, and the images needed to redraw the figures (including one site at all four altitudes) | 10,296 model queries to six VLMs |
| `audit/` | The blinded human audit: the images exactly as the models received them, two auditors' answers, the key, and the scores | 128 images, 2 auditors |
| `flight/` | Frames from the team's balloon flight with per-frame telemetry, and the photometric calibration derived from them | 374 frames |
| `manifests/` | The 230 candidate site centres from discovery, and documented example site and source manifests | 230 candidates |
| `schemas/` | JSON Schemas for every record type, exported from the code | 19 schemas |

**What does an instance look like?** For the follow-up experiments, an instance is one
query: a rendered view (identified by site, altitude, geometry and edit condition), the
question asked, and the model's structured answer (yes, no or abstain; a confidence from 0
to 100; up to six cited cells on a 6×6 grid), with the apparent width of the queried feature
and the matched-filter statistic of the road segment. `followup/README.md` documents every
field.

**Is there a label?** The benchmark's labels are not human annotations: presence and
location come from independent public map layers projected through the same camera as the
image, and admitted only where two sources agree (gate G2). The human audit adds two
independent auditors' judgements of whether a road, track or path is visible.

**Is anything missing?** Yes:

- The rendered main-set views (1,200 views of 120 sites) are not stored here. They are
  regenerated deterministically from the public sources by the code repository's
  `canyonbench trace` commands with the frozen configuration.
- The main run's per-query records (36,545 queries to nine systems) are not part of this
  release; their results are reported in the paper.
- Three of the 377 calibration frames, taken within about 700 m of the launch pad, are
  withheld because they show the launch facility at close range.

**Does it contain personal or sensitive data?** No personal data. Auditors are identified
only as auditor 1 and auditor 2. The rendered views are overhead images at 2 m per pixel
or coarser, and the published flight frames start about 700 m above the launch pad; people
are not identifiable in either.

## Collection process

- **Imagery and map layers:** USDA NAIP orthophotos; water from the USGS National
  Hydrography Dataset; roads from Census TIGER/Line and OpenStreetMap; fields from the USDA
  Cropland Data Layer; terrain from USGS 3DEP. Sites were discovered automatically in frozen
  regions and admitted by four gates (time alignment, cross-source consensus, resolvability,
  and an exclusion-only detector).
- **Model answers:** collected through one protocol (768 px JPEG input at quality 90,
  temperature 0 where the API allows, strict JSON output, three retries before a format
  failure is recorded). Proprietary models were queried through the OpenRouter API;
  Qwen3-VL-8B was self-served with vLLM in bfloat16 on a Lambda Cloud GPU instance.
- **Human audit:** two auditors who did not build the benchmark judged 128 images in
  independent random orders, without group labels, after quality checks specified before
  scoring.
- **Balloon flight:** a payload camera on a NASA TechRise high-altitude balloon flight over
  the Glen and Marble Canyon corridor near Page, Arizona, reaching about 24 km. Frames were
  extracted at one per second, joined to the flight log, and subsampled; telemetry comes
  from the payload's own logger.

## Preprocessing

Views are rendered on a 2 m working grid and only ever downsampled. Follow-up edits
(verified removal, blur, coarsening, optical blur) are described in `followup/README.md` and
implemented in the code repository's `experiments/`. Frames are stored as extracted, with no
colour correction.

## Uses

**Intended:** evaluating whether models' presence and location claims follow the visual
evidence; studying behaviour below the resolution limit; developing verification checks
that use known geometry (map overlap, apparent width from camera metadata).

**Not intended:** training or evaluating systems for surveillance of people or vehicles.
Results come from mostly dryland US scenes with US imagery; do not generalise them to other
regions or sensors without testing.

**Known limitations:** removal and the audit rest on 160 road views of 16 sites, 13 of them
in drylands; the road-free scenes are barren dryland, where washes resemble tracks; the
audit has two auditors with fair-to-moderate agreement on removed views (Cohen's κ
0.36–0.50); the matched filter assumes map-to-image registration and misses some visible
roads; road widths were measured by hand at one segment per site (±2 m).

## Distribution and maintenance

Distributed through this GitHub repository under the licences in [LICENSE.md](LICENSE.md).
Issues and corrections are welcome through GitHub issues on either repository.
