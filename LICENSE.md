# Licence

## Our contributions: CC BY 4.0

Unless a file says otherwise, the material in this repository that the CanyonBench-Trace
authors created is licensed under the
[Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
This covers the site and source manifests, the follow-up image-set manifests and analysis
outputs, the model answers we collected, the matched-filter and U-Net reference outputs,
the human-audit images, answers, key and scores, the balloon-flight frames and telemetry,
and the documentation. Please cite the paper (see [CITATION.cff](CITATION.cff)).

The scripts in `scripts/` are released under the MIT licence, like the code repository.

## Third-party sources

The rendered imagery and map layers are derived from public sources. Their terms apply to
the derived pixels and masks here:

| Source | Provider | Terms |
|:--|:--|:--|
| National Agriculture Imagery Program (NAIP) orthophotos | USDA Farm Production and Conservation Business Center | Public domain |
| National Hydrography Dataset (NHD) | U.S. Geological Survey | Public domain |
| 3D Elevation Program (3DEP) | U.S. Geological Survey | Public domain |
| TIGER/Line road features | U.S. Census Bureau | Public domain |
| Cropland Data Layer (CDL) | USDA National Agricultural Statistics Service | Public domain |
| Road features | OpenStreetMap contributors | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/); © OpenStreetMap contributors |

Road masks that use OpenStreetMap features contain information from OpenStreetMap, made
available under the Open Database License.

## Model outputs

The answers in `followup/predictions/` were produced by commercial and open-weight models
(GPT-5.6-sol, Claude-Opus-5, Gemini-3.1-Pro, Qwen3.8-Max through the OpenRouter API, and
Qwen3-VL-235B and Qwen3-VL-8B). They are released for research on model behaviour. They
are not endorsed by, and do not represent, the model providers.

## Balloon-flight frames

The frames in `flight/frames/` come from the team's own payload camera on a NASA TechRise
high-altitude balloon flight, and are released under CC BY 4.0 with the team's permission.
NASA support for the flight does not imply NASA endorsement.
