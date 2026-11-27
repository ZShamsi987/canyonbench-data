<h1 align="center">CanyonBench-Trace data</h1>

<p align="center">
  <b>The open data behind CanyonBench-Trace</b><br>
  Every follow-up model answer, pixel-exact road masks for the follow-up views, the blinded
  human audit, and frames from our stratospheric balloon flight. AAAI-27 GSR-VLM Workshop.
</p>

<p align="center">
  <b>Zafir Shamsi</b><br>
  <sub>Benchmark design, data, and experiments · code in <a href="https://github.com/ZShamsi987/canyonbench">canyonbench</a></sub>
</p>

<p align="center">
  <a href="https://github.com/ZShamsi987/canyonbench-data/actions/workflows/validate.yml"><img src="https://github.com/ZShamsi987/canyonbench-data/actions/workflows/validate.yml/badge.svg" alt="validate"></a>
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey" alt="CC BY 4.0"></a>
  <a href="https://github.com/ZShamsi987/canyonbench"><img src="https://img.shields.io/badge/code-canyonbench-2A6DB2" alt="Code repository"></a>
  <a href="https://github.com/ZShamsi987/canyonbench/blob/main/paper/CanyonBench-Trace_AAAI27-GSR-VLM.pdf"><img src="https://img.shields.io/badge/paper-PDF-B31B1B" alt="Paper PDF"></a>
</p>

<p align="center">
  <img src="docs/media/flight_strip.jpg" width="100%" alt="Six frames from the team's high-altitude balloon flight at 3 to 24 km, over canyon country near Lake Powell">
</p>
<p align="center"><sub>Frames from our NASA TechRise balloon payload on the way up to 24 km (GPS altitude). Measured haze, contrast and sharpness from these frames set the photometric degradations in the benchmark.</sub></p>

---

CanyonBench-Trace asks whether aerial vision-language models answer from the pixels. It
renders each view of a real US site together with its map layers through one virtual
camera, so a road's apparent width is known exactly and the road can be removed exactly
where the map puts it. In the paper, the models kept saying "yes, there is a road" after the
road was removed, on images two blinded auditors judged road-free, and when the road was a
fraction of a pixel wide. This repository holds the evidence for those findings, at the
level of every single answer.

## What is here

| Folder | Contents | Size |
|:--|:--|:--|
| [`followup/`](followup/) | The six follow-up experiments: verified removal of the mapped road, the cell-free prompt, the blur test on road-free images, fixed-footprint coarsening with and without optical blur, and new-biome sites. Image-set manifests, every model response, matched-filter and U-Net references, road masks, analysis outputs, and figure inputs. | 10,296 queries to six VLMs |
| [`audit/`](audit/) | The blinded human audit: the images exactly as the models received them, both auditors' answers, the key, the pre-specified quality checks, and the scores. | 128 images |
| [`flight/`](flight/) | Frames from the balloon flight with per-frame telemetry and the payload's spectral readings, and the degradation calibration computed from them. | 374 frames |
| [`manifests/`](manifests/) | The 230 candidate site centres found by automatic discovery, and documented example site and source manifests. | 230 sites |
| [`schemas/`](schemas/) | JSON Schemas for every record the benchmark writes, exported from the code's pydantic models. | 19 schemas |

The models are GPT-5.6-sol, Claude-Opus-5, Gemini-3.1-Pro, Qwen3.8-Max, Qwen3-VL-235B and the
self-served Qwen3-VL-8B. The [dataset card](DATASET_CARD.md) covers motivation, collection,
intended uses and known limitations.

## Load it

Each response is one JSON line with the view's identity, the edit applied, the queried
feature's apparent width, the matched-filter statistic of the road segment, and the model's
structured answer ([field reference](followup/README.md#model-responses-predictions)).

```python
import glob
import pandas as pd

rows = pd.concat(pd.read_json(f, lines=True) for f in sorted(glob.glob("followup/predictions/core/*.jsonl")))
removal = rows[(rows["set"] == "removal") & rows["condition"].isin(["orig", "rm3"])
               & rows["answer"].isin(["yes", "no"])]
yes_rate = removal.assign(yes=removal["answer"].eq("yes")).pivot_table(
    index="model", columns="condition", values="yes", aggfunc="mean")
print(yes_rate.rename(columns={"orig": "unedited", "rm3": "road removed"}).round(2))
```

```text
condition                         unedited  road removed
model
anthropic/claude-opus-5                1.0          0.93
google/gemini-3.1-pro-preview          1.0          0.97
openai/gpt-5.6-sol                     1.0          0.98
qwen/qwen3-vl-235b-a22b-instruct       1.0          0.99
qwen/qwen3-vl-8b-instruct              1.0          0.94
qwen/qwen3.8-max-0902                  1.0          0.96
```

That is the share of committed answers saying "yes" on the 160 follow-up road views, before
and after the mapped road is removed, all altitudes pooled. The paper's stricter numbers
(only views where a matched filter verifies the removal, per altitude, with site-level
intervals) come from the scripts below.

## Reproduce the paper's follow-up numbers

Every analysis and table in the paper's follow-up sections regenerates from this repository
with the scripts in the code repository's [`experiments/`](https://github.com/ZShamsi987/canyonbench/tree/main/experiments):

```bash
git clone https://github.com/ZShamsi987/canyonbench.git
git clone https://github.com/ZShamsi987/canyonbench-data.git
cd canyonbench
uv sync --frozen --extra trace --extra dev
export CANYONBENCH_DATA=../canyonbench-data

uv run python -m experiments.analysis.bands_indexing_context   # resolvability bands, cell indexing, cited context
uv run python -m experiments.analysis.verified_removal         # "yes" kept after verified removal
uv run python -m experiments.audit.score                       # the human audit
```

[`experiments/README.md`](https://github.com/ZShamsi987/canyonbench/blob/main/experiments/README.md)
maps every table, figure and number in the paper to its script and to the files here, and
the conference poster rebuilds from this repository as well.

## How the pieces fit

```mermaid
flowchart LR
    S["Public sources<br/>NAIP · NHD · TIGER · OSM · CDL · 3DEP"] --> G["canyonbench trace<br/>discover · gate · render · intervene"]
    F["flight/<br/>balloon frames"] -->|degradation calibration| G
    G --> V["Rendered views<br/>+ aligned masks"]
    V --> Q["Six VLMs<br/>one JSON protocol"]
    V --> A["audit/<br/>two blinded auditors"]
    Q --> P["followup/predictions"]
    P --> X["experiments/<br/>analyses and tables"]
    A --> X
    X --> R["Paper and poster"]
```

## What is not here

- **The rendered main-set views** (1,200 views of 120 sites) are regenerated deterministically
  from the public sources by `canyonbench trace` with the frozen configuration in the code
  repository; the candidate list in `manifests/` is where discovery starts.
- **The main run's per-query records** (36,545 queries to nine systems) are not part of this
  release. The paper reports their results.
- **Three calibration frames** taken within about 700 m of the launch pad, which show the
  launch facility at close range.

## Validation

`scripts/validate.py` checks the whole repository: every JSON and JSONL file parses, every
prediction row has the required fields and a legal answer, every audit image is in the key
and has two answers, every flight frame matches its checksum and its telemetry row, and no
file contains an absolute path or an email address. It runs in CI on every push.

```bash
python scripts/validate.py
```

## Citation

```bibtex
@inproceedings{shamsi2027canyonbench,
  title     = {{CanyonBench-Trace}: Testing Spatial Grounding in Aerial Vision--Language
               Models under Controlled Camera Geometry},
  author    = {Shamsi, Zafir and Vignesh, Atharva and Mittal, Kunsh and Asefa, Samuel and
               Gentela, Pranav and Kongara, Prabhav and Yogeswaran, Pranav and
               {Saravana kumar}, Krish},
  booktitle = {AAAI-27 Workshop on GSR-VLM},
  year      = {2027}
}
```

## Licence and acknowledgements

Our data are released under [CC BY 4.0](LICENSE.md) and the scripts under MIT. The imagery
and map layers derive from public US government sources and OpenStreetMap (ODbL); see
[LICENSE.md](LICENSE.md) for attribution. Students from South Brunswick High School were
selected as winners of NASA's TechRise Student Challenge, and NASA support paid for the
payload, its balloon flight, and the compute and model access used in this work. Any
opinions, findings, and conclusions here are the authors' own and do not necessarily reflect
the views of NASA.
